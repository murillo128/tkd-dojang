#!/usr/bin/env python3
"""User-flow checks for the ordered illustration review and JSON handoff.

Runs against the real local UI in Chromium. Native clipboard calls are exercised
through the JavaScript bridge contract; this does not emulate Android or its IME.
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.4.2'
PREVIOUS_VERSION = '1.3.3'
BEAR = {'teacherId': 'bear', 'teacherName': 'Maestro Gomi'}
BEAR_INIT = "localStorage.setItem('dojang3.teacher', JSON.stringify('bear'))"
previous_qa = ROOT / 'tools' / 'fixtures' / PREVIOUS_VERSION
parser = argparse.ArgumentParser()
parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
args = parser.parse_args()
if args.out.resolve() == previous_qa.resolve():
    parser.error('The previous release export must remain available for the upgrade check.')
args.out.mkdir(parents=True, exist_ok=True)
catalog = json.loads((ROOT / 'data/catalog.json').read_text())['techniques']
manifest = json.loads((ROOT / 'data/illustration-manifest.json').read_text())
by_id = {x['id']: x for x in catalog}
ids = [x['id'] for x in catalog]
checks, errors = [], []


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def passed(name, details=None):
    checks.append({'name': name, 'passed': True, 'details': details})
    print('PASS', name, flush=True)


def action(page, name):
    return page.locator(('.debug-editor-actions ' if name == 'debug-note-save' else '') + '[data-action="' + name + '"]')


def enter_review(page):
    if page.locator('.debug-review').count():
        return
    if page.locator('.debug-summary').count():
        action(page, 'debug-continue').click()
        return
    if not page.locator('#modal-root .debug-setting').count():
        action(page, 'settings').click()
    action(page, 'debug-start').click()
    page.wait_for_selector('.debug-review, .debug-summary')


def card_name(page):
    return page.locator('.debug-technique-name').inner_text()


def assert_card(page, index, board_heights=None):
    assert card_name(page) == catalog[index]['name'], (index, card_name(page))
    assert page.locator('.debug-board svg > image').count() == 1
    assert str(index + 1) + ' de 74' in page.locator('.debug-heading').inner_text()
    assert page.locator('.question-face').count() == 0
    if board_heights is not None:
        board_heights[index] = page.locator('.debug-board').evaluate('el => el.offsetHeight')


def snapshot(page, name):
    if page.locator('.debug-board').count():
        page.wait_for_selector('.debug-board svg[data-ready="true"]')
    page.screenshot(path=str(args.out / name), animations='disabled', full_page=True)


def assert_editor_layout(page, label):
    metrics = page.evaluate("""() => {
      const box = selector => {
        const r = document.querySelector(selector).getBoundingClientRect();
        return {x:r.x,y:r.y,width:r.width,height:r.height,right:r.right,bottom:r.bottom};
      };
      const image=box('.debug-board'), editor=box('.debug-editor'), note=box('#debug-note');
      const overlap=Math.max(0,Math.min(image.right,editor.right)-Math.max(image.x,editor.x))
        *Math.max(0,Math.min(image.bottom,editor.bottom)-Math.max(image.y,editor.y));
      return {width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,
        image,editor,note,overlap,
        buttons:[...document.querySelectorAll('.debug-editor-actions button')].map(e=>{
          const r=e.getBoundingClientRect();return {text:e.textContent,x:r.x,y:r.y,width:r.width,height:r.height,right:r.right,bottom:r.bottom};
        })};
    }""")
    assert metrics['overlap'] < 1, (label, metrics)
    assert metrics['scrollWidth'] <= metrics['width'] + 1, (label, metrics)
    assert metrics['image']['height'] >= 90 and metrics['image']['width'] >= 80, (label, metrics)
    for region in [metrics['image'], metrics['note'], *metrics['buttons']]:
        assert region['x'] >= -1 and region['y'] >= -1, (label, metrics)
        assert region['right'] <= metrics['width'] + 1 and region['bottom'] <= metrics['height'] + 1, (label, metrics)
    assert all(x['height'] >= 43 for x in metrics['buttons']), (label, metrics)
    assert page.locator('#modal-root [role="dialog"]').count() == 0
    return metrics


def assert_teacher(payload):
    for item in (payload, *payload['techniques']):
        assert item['teacherId'] == BEAR['teacherId'] and item['teacherName'] == BEAR['teacherName']


def validate_export(payload, expected_notes, reviewed=74, complete=True):
    assert_teacher(payload)
    assert payload['schemaVersion'] == 1
    assert payload['app'] == 'Dojang'
    assert payload['appVersion'] == VERSION, payload['appVersion']
    assert payload['completed'] is complete
    assert payload['reviewId']
    assert payload['startedAt'] and payload['exportedAt']
    rows = payload['techniques']
    assert [x['id'] for x in rows] == ids
    assert len({x['id'] for x in rows}) == 74
    bad = [x for x in rows if x['status'] == 'mal']
    assert {x['id']: x['correction'] for x in bad} == expected_notes
    assert payload['totals'] == {'total':74,'reviewed':reviewed,'ok':reviewed-len(expected_notes),'mal':len(expected_notes),'pending':74-reviewed}
    for row in rows:
        t = by_id[row['id']]
        assert row['name'] == t['name'] and row['category'] == t['category'] and row['dan'] == t['dan']
        assert row['imageSha256'] == manifest[row['id']]['imageSha256']
        assert row['status'] in ['ok','mal','pending']
        if row['status'] == 'ok':
            assert row['correction'] == ''
        if row['status'] != 'pending':
            assert row['reviewedAt']
            assert row['reviewedInVersion'] == payload['appVersion']


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(args.web_root)))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser, headless=True,
            args=['--no-sandbox','--no-zygote','--disable-dev-shm-usage'])
        context = browser.new_context(viewport={'width':393,'height':800}, device_scale_factor=2,
            is_mobile=True,has_touch=True,reduced_motion='reduce')
        context.add_init_script("""window.__nativeCopies=[];window.DojangAndroid={copyReviewJson(text){window.__nativeCopies.push(text);return true;}};""")
        page = context.new_page()
        page.add_init_script(BEAR_INIT)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        original_progress = {'def-08':{'seen':4,'known':2,'review':2,'status':'review','lastAt':123456}}
        original_prefs = {'grade':1,'categories':[],'delay':17,'arrows':True}
        original_session = {'deck':['def-08','pum-03'],'index':0,'answers':[],'revealed':False,'remainingMs':17000,'delay':17,'startedAt':123456,'grade':3,'categories':['defensas','pum'],'reviewOnly':False}
        page.evaluate("""v=>{localStorage.setItem('dojang3.settings',JSON.stringify(v.prefs));localStorage.setItem('dojang3.progress',JSON.stringify(v.progress));localStorage.setItem('dojang3.session',JSON.stringify(v.session));}""",{'prefs':original_prefs,'progress':original_progress,'session':original_session})
        page.reload()
        action(page,'settings').click()
        snapshot(page,'01-configuracion-revision.png')
        enter_review(page)
        # Compare normal cards only. Opening the note editor intentionally changes the layout.
        board_heights = {}
        assert_card(page,0,board_heights)
        assert action(page,'debug-prev').is_disabled()
        snapshot(page,'02-revision-en-orden.png')
        passed('Settings opens all 74 techniques in catalog order, immediately illustrated, independent of study filters')

        action(page,'debug-ok').click()
        assert_card(page,1,board_heights)
        action(page,'debug-bad').click()
        first_note = 'Revisar el apoyo del pie y la orientación de la cadera.'
        page.locator('#debug-note').fill(first_note)
        assert_editor_layout(page,'phone')
        snapshot(page,'03-anotar-sin-tapar-figura.png')
        action(page,'debug-note-save').click()
        assert_card(page,2,board_heights)
        action(page,'debug-prev').click()
        assert_card(page,1)
        action(page,'debug-bad').click()
        assert page.locator('#debug-note').input_value()==first_note
        page.locator('#debug-note').fill('Este borrador se cancela.')
        action(page,'debug-note-cancel').click()
        assert_card(page,1)
        action(page,'debug-bad').click()
        assert page.locator('#debug-note').input_value()==first_note
        action(page,'debug-note-cancel').click()
        action(page,'debug-ok').click()
        assert_card(page,2)
        action(page,'debug-prev').click()
        action(page,'debug-bad').click()
        assert page.locator('#debug-note').input_value()==''
        action(page,'debug-note-cancel').click()
        action(page,'debug-ok').click()
        passed('Previous card restores its review; cancel preserves a saved note; changing Mal to OK removes the correction')

        special_note = 'Gira el puño "hacia abajo" y alinea la muñeca.\nMantén la cadera estable: ñ, á, ü, 🥋. <img src=x onerror="window.__xss=1">'
        action(page,'debug-bad').click()
        page.locator('#debug-note').fill(special_note)
        page.locator('.debug-editor-head [data-action="debug-note-save"]').click()
        assert_card(page,3,board_heights)
        assert page.evaluate('window.__xss || 0')==0
        passed('Closing the note saves it with the correct technique and advances, retaining Spanish, quotes, lines and emoji safely')

        draft_note='Borrador persistente: revisar la rodilla antes de continuar.'
        action(page,'debug-bad').click()
        page.locator('#debug-note').fill(draft_note)
        page.evaluate("window.dispatchEvent(new Event('tkd:pause'));window.dispatchEvent(new Event('tkd:resume'))")
        page.reload()
        enter_review(page)
        assert_card(page,3)
        assert page.locator('#debug-note').is_visible()
        assert page.locator('#debug-note').input_value()==draft_note
        assert page.evaluate('window.TKDNativeBack()') is True
        assert_card(page,4,board_heights)
        action(page,'debug-bad').click()
        action(page,'debug-note-save').click()
        assert_card(page,5)
        passed('Drafts survive lifecycle and reload; Android Back saves and advances; Mal can retain an empty correction')

        # A partial export gives the receiver all IDs, including unreviewed cards.
        action(page,'debug-summary').click()
        action(page,'debug-copy').click()
        page.wait_for_function('() => window.__nativeCopies.length > 0')
        partial=json.loads(page.evaluate('window.__nativeCopies.at(-1)'))
        expected_notes={'pos-03':special_note,'pos-04':draft_note,'pos-05':''}
        validate_export(partial,expected_notes,reviewed=5,complete=False)
        assert page.evaluate('window.__xss || 0')==0
        action(page,'debug-continue').click()
        assert_card(page,5)
        passed('Partial export includes all 74 stable IDs, current reviews and pending cards without modifying study data')

        # Visit every remaining card in order. Collect evidence from rendered names,
        # rather than changing storage or moving the cursor in test-only code.
        for index in range(5,74):
            assert_card(page,index,board_heights)
            if catalog[index]['id']=='def-08':
                arrow=page.locator('.debug-board .motion-arrows')
                assert arrow.locator('path').count()>0
                action(page,'toggle-arrows').click()
                assert arrow.evaluate("e=>getComputedStyle(e).display")=='none'
                action(page,'toggle-arrows').click()
                assert arrow.evaluate("e=>getComputedStyle(e).display")!='none'
                action(page,'zoom-illustration').click()
                page.wait_for_selector('.illustration-zoom svg[data-ready="true"]')
                assert page.locator('.illustration-zoom svg > image').count()==1
                action(page,'close-modal').click()
                assert_card(page,index)
                passed('Arrows and illustration enlargement remain usable within the ordered review')
            if catalog[index]['id']=='pum-16':
                action(page,'debug-bad').click()
                page.locator('#debug-note').fill('Inspección temporal del nombre más largo; se cancelará.')
                layout_results=[]
                for width,height in [(393,800),(393,440),(320,400),(800,393),(768,1024)]:
                    page.set_viewport_size({'width':width,'height':height})
                    page.wait_for_timeout(100)
                    layout_results.append(assert_editor_layout(page,f'{width}x{height}'))
                    if (width,height) in [(393,440),(320,400),(800,393)]:
                        snapshot(page,f'04-editor-{width}x{height}.png')
                page.set_viewport_size({'width':393,'height':800})
                action(page,'debug-note-cancel').click()
                passed('Editor and entire illustration occupy separate regions with a long name, simulated keyboard viewport, landscape and tablet',layout_results)
            action(page,'debug-ok').click()
        page.wait_for_selector('.debug-summary')
        page.wait_for_function('() => window.__nativeCopies.length > 1')
        exported=json.loads(page.evaluate('window.__nativeCopies.at(-1)'))
        validate_export(exported,expected_notes)
        (args.out/'synthetic-completed-export.json').write_text(json.dumps(exported,ensure_ascii=False,indent=2)+'\n')
        snapshot(page,'05-revision-completada.png')
        assert page.evaluate('window.__xss || 0')==0
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.progress'))")==original_progress
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.settings'))")==original_prefs
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))")==original_session
        passed('All 74 cards complete in order and automatically copy one structured JSON; study progress, preferences and saved practice remain intact')
        assert len(board_heights) == 74 and min(board_heights.values()) > 0 and len(set(board_heights.values())) == 1, board_heights
        passed('All 74 review cards use one board height at 393 × 800', board_heights[0])

        before=page.evaluate('window.__nativeCopies.length')
        action(page,'debug-copy').click()
        page.wait_for_function('(n)=>window.__nativeCopies.length>n',arg=before)
        repeated=json.loads(page.evaluate('window.__nativeCopies.at(-1)'))
        validate_export(repeated,expected_notes)
        state=page.evaluate("localStorage.getItem('dojang3.debugReview')")
        assert state
        page.reload()
        enter_review(page)
        assert page.locator('.debug-summary').count()==1
        action(page,'debug-copy').click()
        page.wait_for_function('() => window.__nativeCopies.length>0')
        restored=json.loads(page.evaluate('window.__nativeCopies.at(-1)'))
        validate_export(restored,expected_notes)
        assert restored['reviewId']==exported['reviewId']
        passed('Completed review persists across reload and repeated exports retain the same corrections and review identity')

        # Test browser and legacy copy paths with an actual browser clipboard.
        clipboard_context=browser.new_context(viewport={'width':393,'height':800},
            permissions=['clipboard-read','clipboard-write'],reduced_motion='reduce')
        cp=clipboard_context.new_page()
        cp.add_init_script(BEAR_INIT)
        cp.on('pageerror',lambda e: errors.append(str(e)))
        cp.goto(url)
        cp.evaluate("s=>localStorage.setItem('dojang3.debugReview',s)",state)
        cp.reload()
        enter_review(cp)
        action(cp,'debug-copy').click()
        cp.wait_for_function("() => document.querySelector('#debug-copy-status').textContent.toLowerCase().includes('copiado')")
        browser_export=json.loads(cp.evaluate('navigator.clipboard.readText()'))
        validate_export(browser_export,expected_notes)
        passed('Browser clipboard export writes the same valid JSON when the Android bridge is unavailable')

        cp.evaluate("""() => {
          window.__bridgeAttempts=0;
          window.DojangAndroid={copyReviewJson(){window.__bridgeAttempts++;return false;}};
          Object.defineProperty(navigator.clipboard,'writeText',{configurable:true,value:()=>Promise.reject(new Error('synthetic clipboard denial'))});
        }""")
        action(cp,'debug-copy').click()
        cp.wait_for_function("() => document.querySelector('#debug-copy-status').textContent.toLowerCase().includes('copiado')")
        legacy_export=json.loads(cp.evaluate('navigator.clipboard.readText()'))
        validate_export(legacy_export,expected_notes)
        assert cp.evaluate('window.__bridgeAttempts')>0
        passed('Native failure and Clipboard API denial fall back to a real legacy copy without losing the JSON')

        cp.evaluate("""() => {
          window.DojangAndroid={copyReviewJson(){throw new Error('synthetic bridge failure');}};
          const previous=document.execCommand.bind(document);
          document.execCommand=(command,...rest)=>command==='copy'?false:previous(command,...rest);
        }""")
        action(cp,'debug-copy').click()
        cp.wait_for_selector('textarea.debug-json:visible')
        manual=json.loads(cp.locator('textarea.debug-json').input_value())
        validate_export(manual,expected_notes)
        assert 'copiado' not in cp.locator('#debug-copy-status').inner_text().lower()
        snapshot(cp,'06-exportacion-manual-si-falla-copia.png')
        passed('When every copy path fails, a visible selectable JSON remains available with no false success message')
        clipboard_context.close()

        # A damaged local value should not prevent starting a fresh review.
        damaged=browser.new_context(viewport={'width':393,'height':800},reduced_motion='reduce')
        damaged_page=damaged.new_page()
        damaged_page.add_init_script(BEAR_INIT)
        damaged_page.on('pageerror',lambda e: errors.append(str(e)))
        damaged_page.goto(url)
        damaged_page.evaluate("localStorage.setItem('dojang3.debugReview','{broken-json')")
        damaged_page.reload()
        enter_review(damaged_page)
        assert_card(damaged_page,0)
        passed('Malformed review storage does not crash the app or corrupt the catalog')
        for stale_id in ['removed-technique','__proto__','toString']:
            invalid={'schemaVersion':1,'reviewId':'synthetic-stale-id','startedAt':'2026-12-09T18:00:00Z','updatedAt':'2026-12-09T18:00:00Z','cursor':999,'records':{'pos-01':{'status':'invalid','correction':'discard'},'removed-technique':{'status':'mal','correction':'discard'}},'draft':{'id':stale_id,'text':'A draft with no valid current card'}}
            damaged_page.evaluate("v=>localStorage.setItem('dojang3.debugReview',JSON.stringify(v))",invalid)
            damaged_page.reload()
            enter_review(damaged_page)
            assert_card(damaged_page,0)
            assert damaged_page.locator('.debug-editor').is_hidden()
            assert damaged_page.evaluate("Object.keys(JSON.parse(localStorage.getItem('dojang3.debugReview')).records)")==[]
        passed('Removed IDs, inherited-property IDs, invalid statuses and out-of-range cursors cannot break review navigation')
        damaged.close()

        # Reopen the previous release's synthetic review with the real old hashes.
        prior = json.loads((previous_qa / 'synthetic-completed-export.json').read_text())
        assert prior['appVersion'] == PREVIOUS_VERSION and prior['completed']
        assert [x['id'] for x in prior['techniques']] == ids
        assert len(ids) == len(manifest) == 74
        for row in prior['techniques']:
            ident = row['id']
            actual = (args.web_root / manifest[ident]['image']).read_bytes()
            digest = hashlib.sha256(actual).hexdigest()
            assert digest == manifest[ident]['imageSha256'] == row['imageSha256'], ident
        passed(f'All 74 bundled illustrations match the manifest and the {PREVIOUS_VERSION} export byte for byte')

        old_state = {k:prior[k] for k in ('schemaVersion','reviewId','startedAt','completedAt')}
        record_keys = ('status','correction','reviewedAt','imageSha256','reviewedInVersion')
        old_state.update(cursor=len(ids), draft=None, updatedAt=prior['completedAt'],
                         records={r['id']:{k:r[k] for k in record_keys} for r in prior['techniques']})
        # Seed storage before the first navigation. Reloading a live summary
        # would persist its in-memory review in pagehide over the fixture.
        persisted = {'debugReview':old_state, 'settings':original_prefs,
                     'progress':original_progress, 'session':original_session}
        upgrade = browser.new_context(viewport={'width':393,'height':800}, reduced_motion='reduce',
            storage_state={'cookies':[], 'origins':[{'origin':url.rstrip('/'), 'localStorage':[
                {'name':'dojang3.' + key, 'value':json.dumps(value)} for key,value in persisted.items()
            ]}]})
        page = upgrade.new_page()
        page.add_init_script(BEAR_INIT)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.debugReview'))") == old_state
        enter_review(page)
        assert page.locator('.debug-summary').count() == 1
        old_export = json.loads(page.locator('#debug-json').input_value())
        assert old_export['appVersion'] == VERSION
        assert_teacher(old_export)
        # Exports from 1.3.3 predate the selector. Preserve every old field
        # while attributing the existing reviews to their original teacher.
        attributed = [dict(row, **BEAR) for row in prior['techniques']]
        assert old_export['techniques'] == attributed
        assert old_export['reviewId'] == prior['reviewId']
        action(page,'debug-from-first').click()
        for index in range(3):
            assert_card(page,index)
            action(page,'debug-ok').click()
        action(page,'debug-summary').click()
        updated = json.loads(page.locator('#debug-json').input_value())
        assert updated['reviewId'] == prior['reviewId']
        assert_teacher(updated)
        assert updated['techniques'][3:] == attributed[3:]
        for row in updated['techniques'][:3]:
            assert row['status'] == 'ok' and row['correction'] == ''
            assert row['reviewedInVersion'] == VERSION
            assert row['imageSha256'] == manifest[row['id']]['imageSha256']
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))") == original_session
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.progress'))") == original_progress
        assert page.evaluate("JSON.parse(localStorage.getItem('dojang3.settings'))") == original_prefs
        upgrade.close()
        passed(f'A completed {PREVIOUS_VERSION} review reopens and only re-rated cards take the current version')
        assert not errors,errors
        passed('No JavaScript exceptions across the complete review, persistence, editing and export flows')
        browser.close()
finally:
    server.shutdown()
    report={'appVersion':VERSION,'checks':checks,'javascriptErrors':errors,'validation':'Chromium browser user flows. Native clipboard bridge mocked at its JavaScript boundary; Android clipboard and physical IME not executed. Reduced viewport simulates keyboard space.'}
    (args.out/'debug-review-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

print('ALL',len(checks),'DEBUG REVIEW CHECKS PASSED',flush=True)
