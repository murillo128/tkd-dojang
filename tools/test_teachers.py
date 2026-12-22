#!/usr/bin/env python3
"""Exercise the initial teacher choice, switching and per-teacher reviews."""
import argparse
from functools import partial
import hashlib
from io import BytesIO
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
from xml.etree import ElementTree

from PIL import Image
from playwright.sync_api import sync_playwright
from test_frames import IMAGE_DIRS, assert_pose

ROOT = Path(__file__).resolve().parents[1]
VERSION = ElementTree.parse(ROOT / 'android/AndroidManifest.xml').getroot().attrib[
    '{http://schemas.android.com/apk/res/android}versionName']
NAMES = {'bear': 'Maestro Gomi', 'cat': 'Maestra Nabi'}
PORTRAIT = 'pos-05'


def artwork(teacher, ident):
    return f'{IMAGE_DIRS[teacher]}/{ident}.webp'


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def stored(page, key):
    return page.evaluate("k => JSON.parse(localStorage.getItem('dojang3.' + k))", key)


def click(page, name):
    page.locator(f'[data-action="{name}"]').click()


def check_brand(page, header):
    bar = page.locator(header)
    if header == '.teacher-top':
        assert not bar.locator('.teacher-dan').count()
        assert bar.inner_text().strip() == 'DOJANG'
    logo = bar.locator('.brand img')
    assert logo.get_attribute('src') == 'brand.svg' and logo.get_attribute('alt') == ''
    logo.evaluate('img => img.decode()')
    assert logo.is_visible()
    assert logo.evaluate('''img => {
        const box = img.getBoundingClientRect(), style = getComputedStyle(img);
        return box.width === 44 && Math.abs(box.height - box.width * img.naturalHeight / img.naturalWidth) < 1
            && style.boxShadow === 'none' && style.borderRadius === '0px';
    }''')


def check_portraits(page):
    # Check the screen itself before touching either card. A loaded but
    # unpainted mask on the unselected card used to pass DOM-only checks.
    for teacher in NAMES:
        slot = page.locator(f'.teacher-card[data-teacher-id="{teacher}"] .teacher-portrait')
        image = slot.locator('canvas[data-ready="true"]')
        image.wait_for(state='visible')
        assert image.get_attribute('data-teacher-id') == teacher
        assert image.get_attribute('data-technique') == PORTRAIT
    screen = Image.open(BytesIO(page.screenshot(scale='css'))).convert('RGB')
    for teacher in NAMES:
        box = page.locator(f'.teacher-card[data-teacher-id="{teacher}"] .teacher-portrait').bounding_box()
        x, y, w, h = (box[k] for k in ('x', 'y', 'width', 'height'))
        # The warm and green mountain backgrounds have no dark pixels.
        face = screen.crop((x + w*.20, y + h*.20, x + w*.80, y + h*.68))
        dark = sum(face.convert('L').histogram()[:96])
        assert dark > face.width * face.height * .03, (teacher, 'Missing portrait', dark)


def pick(page, teacher):
    choices = page.locator('.teacher-chooser [data-action="pick-teacher"]')
    assert choices.count() == 2
    check_portraits(page)
    page.locator(f'[data-action="pick-teacher"][data-teacher-id="{teacher}"]').click()
    assert 'de prueba' not in page.locator('.teacher-chooser').inner_text().lower()
    for ident, name in NAMES.items():
        card = page.locator(f'.teacher-card[data-teacher-id="{ident}"] .teacher-copy')
        assert [card.locator(t).inner_text().strip().lower() for t in ('small', 'strong')] == name.lower().split()
    expected = 'Guardar elección' if stored(page, 'teacher') else 'Continuar con ' + NAMES[teacher].split()[1]
    assert page.locator('.teacher-confirm span').text_content() == expected
    assert choices.evaluate_all("""buttons => buttons.filter(b => b.getAttribute('aria-pressed') === 'true')
        .map(b => b.dataset.teacherId)""") == [teacher]


def label(page, container, teacher):
    badge = page.locator(f'{container} .debug-teacher[data-teacher-id="{teacher}"]')
    badge.wait_for(state='visible')
    assert badge.text_content().strip() == NAMES[teacher]
    if container == '.debug-setting':
        assert NAMES[teacher] in page.locator('[data-action="change-teacher"]').text_content()
        assert not page.locator('.teacher-setting [data-action="detail"]').count()


def change(page, target, cancel=False):
    old = stored(page, 'teacher')
    click(page, 'change-teacher')
    check_brand(page, '.teacher-top')
    assert page.get_by_role('button', name='Volver a Ajustes').is_visible()
    current = page.locator('.teacher-chooser [data-action="pick-teacher"][aria-pressed="true"]')
    assert current.get_attribute('data-teacher-id') == old
    pick(page, target)
    if cancel:
        assert page.evaluate('window.TKDNativeBack()') is True
    else:
        click(page, 'confirm-teacher')
    expected = old if cancel else target
    label(page, '.debug-setting', expected)
    assert stored(page, 'teacher') == expected


def illustration(page, container, ident, teacher):
    try:
        assert_pose(page, container, ident, teacher)
    except Exception as exc:
        state = page.evaluate('''() => [...document.querySelectorAll('svg.technique-illustration')]
            .map(s => [s.dataset.technique, s.dataset.teacherId, s.dataset.ready,
                       s.parentElement.querySelector('img.pose-original')?.getAttribute('src')])''')
        raise AssertionError((teacher, ident, state, page.locator('body').inner_text()[:250])) from exc


def save_correction(page, text):
    click(page, 'debug-bad')
    note = page.locator('#debug-note')
    assert note.input_value() == ''
    note.fill(text)
    page.locator('.debug-editor-actions [data-action="debug-note-save"]').click()


def report(page, teacher, note, digests):
    label(page, '.debug-summary', teacher)
    data = json.loads(page.locator('#debug-json').input_value())
    rows = data['techniques']
    assert data['app'] == 'Dojang'
    assert data['appVersion'] == VERSION and data['completed']
    assert data['totals'] == {'total': 74, 'reviewed': 74, 'ok': 73, 'mal': 1, 'pending': 0}
    assert [row['id'] for row in rows] == list(digests)
    for entry in (data, *rows):
        assert (entry['teacherId'], entry['teacherName']) == (teacher, NAMES[teacher])
    for row in rows:
        ident = row['id']
        assert row['imageSha256'] == digests[ident], (teacher, ident)
        assert row['status'] == ('mal' if ident == PORTRAIT else 'ok')
        assert row['correction'] == (note if ident == PORTRAIT else '')
    return data


def review_all(page, teacher, note, digests, out):
    before = page.evaluate('window.__copies.length')
    click(page, 'debug-start')
    label(page, '.debug-heading', teacher)
    for position, ident in enumerate(digests, 1):
        if position % 10 == 0:
            print(teacher, position, ident, flush=True)
        illustration(page, '.debug-board', ident, teacher)
        assert page.locator('#debug-counter').text_content() == f'{position} de 74'
        if ident == PORTRAIT:
            if teacher == 'cat':
                page.screenshot(animations='disabled', path=str(out / 'teachers-03-review.png'))
            save_correction(page, note)
        else:
            click(page, 'debug-ok')
    data = report(page, teacher, note, digests)
    page.wait_for_function('n => window.__copies.length === n + 1', arg=before)
    assert json.loads(page.evaluate('window.__copies.at(-1)')) == data
    click(page, 'debug-exit')
    return data


def check_catalog(page, teacher, ids, out):
    click(page, 'catalog')
    assert page.locator('.reference-row').evaluate_all('rows => rows.map(r => r.dataset.id)') == ids
    sources = page.evaluate('''() => Object.fromEntries(Object.entries(TKD_ILLUSTRATION_DATA)
        .map(([id, row]) => [id, [row.sourceUrl, row.sourceTitle]]))''')
    for ident in ids:
        page.locator(f'.reference-row[data-id="{ident}"]').click()
        illustration(page, '.detail-diagram', ident, teacher)
        url, title = sources[ident]
        links = page.locator('.modal-body a')
        assert links.count() == int(bool(url)), (teacher, ident, 'unexpected reference count')
        if url:
            assert links.get_attribute('href') == url and links.text_content() == title, (teacher, ident)
        assert page.locator('.modal [data-action="source"]').is_visible(), (teacher, ident, 'missing local page')
        if ident == PORTRAIT and teacher == 'cat':
            page.screenshot(animations='disabled', path=str(out / 'teachers-02-detail.png'))
        click(page, 'close-modal')
    click(page, 'home')


def choose_first(page, teacher):
    click(page, 'confirm-teacher')
    page.wait_for_selector('.home')
    assert stored(page, 'teacher') == teacher
    assert not page.locator('.teacher-chooser, .detail-diagram, #modal-root [role="dialog"]').count()
    page.reload()
    page.wait_for_selector('.home')
    assert stored(page, 'teacher') == teacher
    assert not page.locator('.teacher-chooser, .detail-diagram').count()


def check_expanded_review(browser, url, device, errors, digest):
    # A student who already reviewed the first cat image must be offered
    # the 73 new cards, retaining the existing correction and review ID.
    timestamp = '2026-12-19T00:00:00Z'
    note = 'Conservar la corrección original.'
    old = dict(schemaVersion=1, teacherId='cat', reviewId='synthetic-cat-review',
               startedAt=timestamp, updatedAt=timestamp, completedAt=timestamp,
               cursor=1, cursorId=None, draft=None,
               records={PORTRAIT: dict(status='mal', correction=note, imageSha256=digest,
                                       reviewedAt=timestamp, reviewedInVersion='1.4.0')})
    state = [{'name': 'dojang3.teacher', 'value': json.dumps('cat')},
             {'name': 'dojang3.debugReview.cat', 'value': json.dumps(old)}]
    page = browser.new_page(**device, storage_state={'cookies': [], 'origins': [
        {'origin': url.rstrip('/'), 'localStorage': state}]})
    page.set_default_timeout(5000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url)
    click(page, 'settings')
    click(page, 'debug-start')
    illustration(page, '.debug-board', 'pos-01', 'cat')
    click(page, 'debug-summary')
    result = json.loads(page.locator('#debug-json').input_value())
    assert result['reviewId'] == old['reviewId'] and not result['completed']
    assert result['totals'] == dict(total=74, reviewed=1, ok=0, mal=1, pending=73)
    row, = [r for r in result['techniques'] if r['id'] == PORTRAIT]
    assert result['teacherName'] == row['teacherName'] == NAMES['cat']
    assert row['teacherId'] == 'cat' and row['correction'] == note
    assert row['reviewedInVersion'] == '1.4.0' and row['imageSha256'] == digest
    page.close()


def run(browser, url, web, out):
    checks, errors = [], []

    def passed(name):
        checks.append(name)
        print('PASS', name, flush=True)

    catalog = json.loads((ROOT / 'data/catalog.json').read_text())['techniques']
    ids = [row['id'] for row in catalog]
    assert len(ids) == len(set(ids)) == 74
    hashes = {teacher: {ident: hashlib.sha256((web / artwork(teacher, ident)).read_bytes()).hexdigest()
                        for ident in ids} for teacher in NAMES}
    assert set(hashes['cat'].values()).isdisjoint(hashes['bear'].values()), 'A cat card reused bear artwork'

    device = dict(viewport={'width': 393, 'height': 800}, device_scale_factor=2,
                  is_mobile=True, has_touch=True, reduced_motion='reduce')
    first = browser.new_page(**device)
    first.set_default_timeout(5000)
    first.on('pageerror', lambda e: errors.append(str(e)))
    first.goto(url)
    first.wait_for_selector('.teacher-chooser')
    check_brand(first, '.teacher-top')
    pick(first, 'bear')
    choose_first(first, 'bear')
    check_brand(first, '.topbar')
    assert first.locator('.grade-control [data-grade="3"]').is_visible()
    passed('Both mobile headers load the belt mark and only home offers grade selection')
    check_catalog(first, 'bear', ids, out)
    first.close()
    passed('All 74 bear cards show matching artwork, local pages and available federation links')

    # An upgrading student has a saved session, but no teacher preference.
    study = {
        'settings': {'grade': 3, 'delay': 12, 'arrows': True,
                     'categories': ['posiciones', 'defensas', 'ataques', 'pum']},
        'progress': {PORTRAIT: {'seen': 3, 'known': 1, 'review': 2, 'status': 'review', 'lastAt': 123456}},
        'session': {'deck': [PORTRAIT, 'pos-01'], 'index': 0, 'answers': [], 'revealed': False,
                    'remainingMs': 7300, 'delay': 12, 'grade': 3, 'categories': ['posiciones'],
                    'startedAt': 123456, 'reviewOnly': False},
    }
    initial = [{'name': 'dojang3.'+k, 'value': json.dumps(v)} for k, v in study.items()]
    page = browser.new_page(**device,
                            storage_state={'cookies': [], 'origins': [{'origin': url.rstrip('/'),
                                                                      'localStorage': initial}]})
    page.set_default_timeout(5000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""window.__copies = [];
        window.DojangAndroid = {copyReviewJson(value) { window.__copies.push(value); return true; }};""")
    page.goto(url)
    page.wait_for_selector('.teacher-chooser')
    assert stored(page, 'teacher') is None
    pick(page, 'cat')
    check_portraits(page)
    page.screenshot(animations='disabled', path=str(out / 'teachers-01-selector.png'))
    choose_first(page, 'cat')
    check_catalog(page, 'cat', ids, out)
    passed('All 74 cat cards show matching artwork, local pages and available federation links')

    click(page, 'settings')
    label(page, '.debug-setting', 'cat')
    change(page, 'bear', cancel=True)
    cat_note = 'Revisar el apoyo de la gata.'
    cat = review_all(page, 'cat', cat_note, hashes['cat'], out)
    assert stored(page, 'debugReview') is None
    passed('Back cancels switching and all 74 cat illustrations and hashes match the copied JSON')

    change(page, 'bear')
    cat_state = stored(page, 'debugReview.cat')
    assert cat_state['records'][PORTRAIT]['correction'] == cat_note
    bear_note = 'Revisar la rodilla del oso.'
    bear = review_all(page, 'bear', bear_note, hashes['bear'], out)
    assert bear['reviewId'] != cat['reviewId']
    assert stored(page, 'debugReview.cat') == cat_state
    passed('All 74 bear illustrations and hashes match the copied JSON without altering the cat review')

    change(page, 'cat')
    passed('Both portraits are painted before any tap on first launch and when changing either teacher')
    click(page, 'debug-start')
    restored = report(page, 'cat', cat_note, hashes['cat'])
    assert restored['reviewId'] == cat['reviewId'] and restored['techniques'] == cat['techniques']
    assert stored(page, 'debugReview')['records'][PORTRAIT]['correction'] == bear_note
    assert {key: stored(page, key) for key in study} == study
    passed('Changing back restores the correct review, preferences, progress and saved session')
    page.close()
    check_expanded_review(browser, url, device, errors, hashes['cat'][PORTRAIT])
    assert not errors, errors
    passed('The previous one-card cat review resumes with 73 pending and the original note intact')
    (out / 'teacher-verification.json').write_text(json.dumps({
        'appVersion': VERSION, 'checks': checks, 'imageHashes': hashes, 'javascriptErrors': errors,
        'validation': 'Chromium with a simulated Android clipboard bridge'
    }, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
    parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
    parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(args.web_root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=args.browser, args=['--no-sandbox', '--disable-dev-shm-usage'])
            run(browser, f'http://127.0.0.1:{server.server_port}/', args.web_root, args.out)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
