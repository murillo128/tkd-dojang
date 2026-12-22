#!/usr/bin/env python3
"""Test teacher choice, home and both sets of 74 teacher cards from the signed APK.

This focused browser check uses an isolated profile and assets extracted from the
signed package. It does not emulate Android clipboard, keyboard or installation.
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path
import tempfile
import threading
import zipfile

from playwright.sync_api import sync_playwright
from verify_release import (APP_NAME, DEFERRED, EXPECTED_UI_CHANGES, PREVIOUS_VERSION, PROJECT, RELEASE_REPORT,
                            TEACHER_NAMES, VERSION, VERSION_CODE)


# Keep the 1.3.1 regression set, including the two-arrow Kolcho Maki card.
REGRESSION_CARDS = {
    'pos-03', 'pos-12', 'def-08', 'def-09', 'def-22', 'def-23', 'ata-05', 'ata-07', 'ata-08',
    'pum-12', 'pum-13', 'pum-17', 'pum-18', 'pum-21', 'pum-22',
}


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check_offline_privacy(page):
    settings = page.locator('.modal [data-action="privacy"]')
    assert settings.is_visible()
    before = page.evaluate('() => ({...localStorage})')
    page.context.set_offline(True)
    try:
        settings.click()
        assert page.locator('#modal-title').inner_text() == 'Política de privacidad'
        body = page.locator('.modal-body').inner_text().casefold()
        for term in ('dojang', 'portapapeles', 'contacto'):
            assert term in body, f'Missing privacy information: {term}'
        assert page.locator('.modal [data-action="privacy-back"]').is_visible()
    finally:
        page.context.set_offline(False)
    page.locator('.modal [data-action="privacy-back"]').click()
    assert settings.is_visible() and page.locator('[data-delay-input]').is_visible()
    assert page.evaluate('() => ({...localStorage})') == before, 'Privacy changed user data'


def check_brand(page):
    mark = page.locator('.brand img')
    mark.wait_for(state='visible')
    assert mark.get_attribute('src') == 'brand.svg', 'Header must use the outlined belt'
    mark.evaluate('image => image.decode()')


def check_portraits(page):
    # Inspect before interacting with either card, particularly the unselected one.
    for teacher in TEACHER_NAMES:
        portrait = page.locator(f'.teacher-card[data-teacher-id="{teacher}"] .teacher-portrait canvas[data-ready="true"]')
        portrait.wait_for(state='visible', timeout=5000)
        assert portrait.get_attribute('data-teacher-id') == teacher
        assert portrait.evaluate("""canvas => {
            const {width:w, height:h} = canvas;
            const data = canvas.getContext('2d').getImageData(0,0,w,h).data;
            let visible = 0;
            for(let i=3;i<data.length;i+=4) if (data[i]>180) visible++;
            return visible > w*h*0.1;
        }"""), f'Missing {teacher} portrait'


def verify_deck(page, teacher, by_id, release, output):
    ordered = list(by_id)
    hashes = release['catImageSha256' if teacher == 'cat' else 'imageSha256']
    dimensions = release['catImageDimensions' if teacher == 'cat' else 'imageDimensions']
    assert set(hashes) == set(dimensions) == set(by_id)
    cards, board_boxes, image_results = [], {}, []
    page.evaluate('''deck => {
      localStorage.setItem('dojang3.settings', JSON.stringify({grade:3,
        categories:['posiciones','defensas','ataques','pum'], delay:0, arrows:true}));
      localStorage.setItem('dojang3.session', JSON.stringify({deck,index:0,answers:[],
        revealed:true,delay:0,remainingMs:0,reviewOnly:false}));
    }''', ordered)
    page.reload()
    page.locator('[data-action="resume"]').click()
    for ident in ordered:
        if page.locator('.question-face').count():
            page.locator('.name-panel').click()
        svg = page.locator('.diagram-board svg.technique-illustration[data-ready="true"]')
        svg.wait_for(timeout=10000)
        assert svg.get_attribute('data-technique') == ident
        assert svg.get_attribute('data-teacher-id') == teacher, (teacher, ident, 'wrong teacher')
        assert page.locator('.technique-name').inner_text() == by_id[ident]['name']
        original = page.locator('.diagram-board .pose-original')
        composite = page.locator('.diagram-board .pose-composite')
        assert original.is_visible() and composite.is_visible(), (teacher, ident, 'missing illustration')
        checks = page.evaluate('''async ([id, teacher]) => {
          const base = window.TKD_ILLUSTRATION_DATA[id];
          const d = teacher === 'cat' ? {...base, ...window.TKD_CAT_ILLUSTRATIONS[id]} : base;
          const image = document.querySelector('.diagram-board .pose-original');
          const composite = document.querySelector('.diagram-board .pose-composite');
          await image.decode();
          const svg=document.querySelector('.diagram-board .technique-illustration');
          const paths=[...svg.querySelectorAll('.motion-arrows > g > path')].map(e=>e.getAttribute('d'));
          const box=s=>{const r=document.querySelector(s).getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right};};
          return {image:image.getAttribute('src'), imageSha256:d.imageSha256,
            originalBox:box('.diagram-board .pose-original'), compositeBox:box('.diagram-board .pose-composite'),
            compositeDimensions:[composite.width,composite.height],
            expectedPaths:(d.arrows||[]).map(p=>p.d), paths,
            arrowsVisible:getComputedStyle(svg.querySelector('.motion-arrows')).display!=='none',
            caption:document.querySelector('.answer-caption').textContent,
            expectedCaption:d.description, captionBox:box('.answer-caption'),
            noteBox:box('.answer-note'), nameBox:box('.technique-name'), panelBox:box('.name-panel'),
            controlsBox:box('.practice-actions'), imageBox:box('.diagram-board .technique-illustration'),
            boardBox:box('.diagram-board'), expectedImage:d.image,
            dimensions:[image.naturalWidth,image.naturalHeight],
            width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth};
        }''', [ident, teacher])
        assert checks['paths'] == checks['expectedPaths'], ident + ': arrow paths differ'
        assert not checks['paths'] or checks['arrowsVisible'], ident + ': arrows hidden'
        assert checks['image'] == checks['expectedImage'], ident + ': wrong image reference'
        assert checks['caption'] == checks['expectedCaption'], ident + ': caption differs'
        assert checks['imageSha256'] == hashes[ident] == release['webAssetSha256'][checks['image']]
        assert checks['dimensions'] == dimensions[ident], (teacher, ident, 'wrong image dimensions')
        assert checks['compositeDimensions'] == dimensions[ident], (teacher, ident, 'wrong canvas dimensions')
        assert checks['originalBox'] == checks['compositeBox'] == checks['imageBox'], (teacher, ident, 'layer alignment')
        image_results.append({'id':ident, 'teacherId':teacher, 'loaded':True, 'image':checks['image'],
                              'width':checks['dimensions'][0], 'height':checks['dimensions'][1]})
        assert checks['captionBox']['bottom'] <= checks['panelBox']['top'] + 2, ident + ': caption overlaps name'
        assert checks['noteBox']['bottom'] <= checks['panelBox']['top'] + 2, ident + ': reference overlaps name'
        assert checks['nameBox']['bottom'] <= checks['controlsBox']['top'] + 2, ident + ': name overlaps controls'
        assert checks['controlsBox']['bottom'] <= checks['height'] + 2, ident + ': controls clipped'
        assert checks['scrollWidth'] <= checks['width'] + 1, ident + ': horizontal overflow'
        box = checks['boardBox']
        assert 0 <= box['top'] < box['bottom'] <= checks['height'], (ident, box)
        assert 0 <= box['left'] < box['right'] <= checks['width'], (ident, box)
        reference = board_boxes.get(ordered[0], box)
        assert all(abs(box[edge]-reference[edge]) < 0.5 for edge in reference), (ident, reference, box)
        board_boxes[ident] = box
        if ident == 'ata-07':
            assert checks['paths'] == ['M 34 34.5 Q 40 26 59 21'], 'Wrong backfist trajectory'
            path = svg.locator('.motion-arrows > g > path')
            assert path.get_attribute('stroke') == '#2155e4'
            marker = svg.get_attribute('id') + '-backfist'
            assert path.get_attribute('marker-end') == f'url(#{marker})'
            assert svg.locator(f'#{marker} path').get_attribute('fill') == '#2155e4'
        if ident in ('pum-22', 'ata-07'):
            count = 2 if ident == 'pum-22' else 1
            assert len(set(checks['paths'])) == len(checks['paths']) == count
            toggle = page.locator('.artwork-controls [data-action="toggle-arrows"]:visible')
            motion = svg.locator('.motion-arrows')
            assert toggle.count() == 1 and toggle.get_attribute('aria-pressed') == 'true'
            for pressed in ('false', 'true'):
                toggle.click()
                assert toggle.get_attribute('aria-pressed') == pressed
                assert motion.evaluate("el => getComputedStyle(el).display !== 'none'") == (pressed == 'true')
                assert original.get_attribute('src') == checks['image']
                assert original.is_visible() and composite.is_visible()
            assert svg.locator('.motion-arrows > g > path').count() == count
        if ident in REGRESSION_CARDS:
            screenshot = output / f'{teacher}-{ident}-con-flechas.png'
            page.screenshot(path=str(screenshot), animations='disabled')
            cards.append({'id':ident, 'teacherId':teacher, 'name':by_id[ident]['name'], 'imageSha256':checks['imageSha256'],
                'arrowCount':len(checks['paths']), 'arrowsVisible':checks['arrowsVisible'], 'arrowPathsMatchPackagedData':True,
                'caption':checks['caption'], 'controlsVisible':True,
                'screenshot':str(screenshot.relative_to(PROJECT)) if screenshot.is_relative_to(PROJECT) else str(screenshot),
                'layout':{key:checks[key] for key in ('width','height','scrollWidth','captionBox','nameBox','controlsBox','imageBox')}})
        page.locator('[data-action="answer"][data-known="true"]').click()
    assert len(board_boxes) == 74 and len(cards) == len(REGRESSION_CARDS)
    return board_boxes, cards, image_results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk', type=Path, default=PROJECT / 'dist/Dojang-3-Dan.apk')
    parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
    parser.add_argument('--out', type=Path, default=PROJECT / f'qa/revision-{VERSION}')
    parser.add_argument('--release-report', type=Path, default=RELEASE_REPORT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    browser_path = args.browser
    if not browser_path:
        candidate = PROJECT.parent / 'tooling/headless/chrome-headless-shell-linux64/chrome-headless-shell'
        if candidate.is_file():
            browser_path = str(candidate)
    catalog = json.loads((PROJECT / 'data/catalog.json').read_text())['techniques']
    by_id = {row['id']: row for row in catalog}
    ordered = [row['id'] for row in catalog]
    assert len(ordered) == len(by_id) == 74
    assert REGRESSION_CARDS <= by_id.keys() and len(REGRESSION_CARDS) == 15
    assert DEFERRED in by_id and DEFERRED not in REGRESSION_CARDS
    apk_sha256 = hashlib.sha256(args.apk.read_bytes()).hexdigest()
    release = json.loads(args.release_report.read_text())
    assert release['apkSha256'] == apk_sha256 and release['version'] == VERSION
    assert release['versionCode'] == VERSION_CODE and release['teacherAwareReview']
    assert release['applicationLabel'] == APP_NAME and release['launcherIcons']
    assert release['nativeSourceUnchanged'] and release['targetSdkVersion'] == 36
    assert release['previousVersion'] == PREVIOUS_VERSION and not release['illustrationRendererUpdated']
    assert set(release['authorizedWebAssetChanges']) == EXPECTED_UI_CHANGES
    assert release['teacherNames'] == TEACHER_NAMES
    assert not release['changedImagesSince1_4_5']
    assert release['changedMetadataSince1_4_5'] == sorted(ordered)
    assert release['federationReferencesOnly']
    assert release['unchangedIllustrationCount'] == 148 and release['deferredIllustrationsUnchanged'] == [DEFERRED]
    assert release['teacherImageCounts'] == {'bear': 74, 'cat': 74}
    assert release['techniqueCount'] == 74 and release['imageCount'] == 148
    errors = []
    cards = []
    board_boxes = {}
    image_results = []

    with tempfile.TemporaryDirectory(prefix='dojang-packaged-cards-') as scratch:
        web = Path(scratch) / 'web'
        web.mkdir()
        with zipfile.ZipFile(args.apk) as archive:
            for name in archive.namelist():
                if not name.startswith('assets/') or name.endswith('/'):
                    continue
                target = (web / name.removeprefix('assets/')).resolve()
                assert target.is_relative_to(web.resolve())
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0),
            functools.partial(QuietHandler, directory=str(web)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}/'
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=browser_path, headless=True,
                    args=['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'])
                context = browser.new_context(viewport={'width':393, 'height':800},
                    device_scale_factor=2, is_mobile=True, has_touch=True, reduced_motion='reduce')
                page = context.new_page()
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(url)
                assert page.title() == APP_NAME, 'Stale web title'
                check_brand(page)
                assert page.locator('.teacher-top').inner_text().strip().upper() == APP_NAME.upper()
                assert not page.locator('.teacher-dan').count(), 'Selector still shows a grade badge'
                check_portraits(page)
                page.screenshot(path=str(args.out / 'selector.png'), animations='disabled')
                page.locator('[data-action="pick-teacher"][data-teacher-id="bear"]').click()
                page.locator('[data-action="confirm-teacher"]').click()
                page.wait_for_selector('.category-card')
                check_brand(page)
                grades = page.locator('[data-action="grade"]')
                assert grades.evaluate_all('buttons => buttons.map(b => b.dataset.grade)') == ['1', '2', '3']
                assert page.locator('.category-card').count() == 4
                assert not page.locator('[data-delay-panel], [data-delay-input], [data-action="delay"]').count()
                assert 'un paso más en el camino' not in page.locator('body').inner_text().lower()
                page.screenshot(path=str(args.out / 'inicio.png'), animations='disabled')
                page.locator('[data-action="settings"]').click()
                assert page.locator('[data-delay-input]').input_value() == '5'
                page.locator('[data-action="delay"][data-delay="8"]').click()
                page.locator('[data-action="close-modal"]').click()
                page.reload()
                page.locator('[data-action="settings"]').click()
                assert page.locator('[data-delay-input]').input_value() == '8'
                check_offline_privacy(page)
                assert page.locator('[data-delay-input]').input_value() == '8'
                page.locator('[data-action="close-modal"]').click()
                page.set_viewport_size({'width':320, 'height':480})
                layout = page.evaluate('''() => {
                    const top = action => document.querySelector('[data-action="'+action+'"]').getBoundingClientRect().top;
                    const fixed = () => ['settings','grade','start'].map(top);
                    let list = document.querySelector('.category-card').parentElement;
                    while (list && !['auto','scroll'].includes(getComputedStyle(list).overflowY)) list=list.parentElement;
                    if (!list || list===document.body || list===document.documentElement) return null;
                    const before = fixed();
                    const first = top('category');
                    list.scrollTop = list.scrollHeight;
                    return {before, after:fixed(), listScroll:list.scrollTop, moved:first-top('category'),
                        documentOverflow:document.scrollingElement.scrollHeight-innerHeight,
                        bottom:document.querySelector('[data-action="start"]').getBoundingClientRect().bottom};
                }''')
                assert layout and layout['before'] == layout['after'], layout
                assert layout['listScroll'] > 0 and layout['moved'] > 0, layout
                assert layout['documentOverflow'] <= 1 and layout['bottom'] <= 481, layout
                page.set_viewport_size({'width':393, 'height':800})
                for teacher, name in TEACHER_NAMES.items():
                    if teacher == 'cat':
                        page.close()
                        page = context.new_page()
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.add_init_script("localStorage.setItem('dojang3.teacher', JSON.stringify('cat'))")
                        page.goto(url)
                    page.locator('[data-action="settings"]').click()
                    assert page.locator('.teacher-setting strong').text_content() == name
                    badge = page.locator(f'.debug-setting .debug-teacher[data-teacher-id="{teacher}"]')
                    assert badge.text_content() == name
                    page.locator('[data-action="change-teacher"]').click()
                    check_portraits(page)
                    page.screenshot(path=str(args.out / f'selector-from-{teacher}.png'), animations='disabled')
                    page.locator('[data-action="cancel-teacher"]').click()
                    assert page.locator('.teacher-setting strong').text_content() == name
                    page.locator('[data-action="close-modal"]').click()
                    boxes, regression, images = verify_deck(page, teacher, by_id, release, args.out)
                    board_boxes[teacher] = boxes
                    cards.extend(regression)
                    image_results.extend(images)
                for ident in ordered:
                    bear, cat = board_boxes['bear'][ident], board_boxes['cat'][ident]
                    assert all(abs(cat[k] - v) < 0.5 for k, v in bear.items()), (ident, bear, cat)
                assert not errors, errors
                browser_version = browser.version
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
    report = {'version':VERSION, 'apkSha256':apk_sha256,
        'scope':'Teacher selection, home, offline privacy, timer settings, 148 teacher cards and 30 regression screenshots at 393 × 800.',
        'privacyAvailableOffline':True, 'federationReferencesOnly':True,
        'bothPortraitsBeforeSelection':True, 'blueBackfistArrowVerified':True,
        'branding':{'headerIcon':'brand.svg', 'selectorGradeBadge':False, 'gradeChoices':[1, 2, 3]},
        'home':{'settingsTimerOnly':True, 'timerPersistsAfterReload':True, 'compactLayout320x480':layout},
        'source':'Assets extracted from final signed APK', 'browserVersion':browser_version,
        'verifiedTeacherNames':TEACHER_NAMES,
        'kolchoMakiTwoArrowsToggleVerified':True,
        'imageCount':len(image_results), 'allImagesDecodedInChromium':True, 'images':image_results,
        'practiceBoards':{'viewport':[393,800], 'stableBounds':True, 'boundsByTeacher':board_boxes},
        'regressionCards':cards, 'javascriptErrors':errors,
        'validation':'Chromium with reduced motion and isolated localStorage; not an Android device/emulator. Arrow placement requires visual review.'}
    destination = args.out / 'packaged-card-verification.json'
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'report':str(destination),'version':VERSION,'apkSha256':apk_sha256,
                      'decodedImages':len(image_results),'measuredBoards':sum(map(len, board_boxes.values())),
                      'capturedCards':len(cards),'javascriptErrors':errors},indent=2))


if __name__ == '__main__':
    main()
