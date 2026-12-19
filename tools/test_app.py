#!/usr/bin/env python3
"""Exercise the bundled UI through actual Chromium, with no external requests."""
import argparse
import functools
import http.server
import json
import os
from pathlib import Path
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.4.3'
parser = argparse.ArgumentParser()
parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
args = parser.parse_args()
out = args.out
out.mkdir(parents=True, exist_ok=True)
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(args.web_root)))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'
checks = []
errors = []

def passed(name, details=None):
    checks.append({'name': name, 'passed': True, 'details': details})
    print('PASS', name, flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.browser, headless=True,
        args=['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'])
    context = browser.new_context(viewport={'width':393,'height':800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = context.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("localStorage.setItem('dojang3.teacher', JSON.stringify('bear'))")
    page.goto(url)
    page.wait_for_selector('.category-card')
    assert page.title() == 'Dojang'
    page.locator('.brand img').evaluate('img => img.decode()')
    passed('Dojang title and vector icon load on the home screen')
    artwork = page.evaluate("""async () => {
      const entries = Object.entries(window.TKD_ILLUSTRATION_DATA || {});
      return await Promise.all(entries.map(async ([id, entry]) => {
        const image = new Image();
        image.src = entry.image;
        try { await image.decode(); return {id, loaded:true, width:image.naturalWidth, height:image.naturalHeight}; }
        catch (_) { return {id, loaded:false}; }
      }));
    }""")
    assert len(artwork) == 74, len(artwork)
    assert all(x['loaded'] and x['width'] >= 700 and x['height'] >= 1000 for x in artwork), artwork
    passed('All 74 separate raster illustrations load from bundled local assets')
    assert page.locator('.category-count').all_text_contents() == ['13','23','15','23']
    assert page.locator('.btn-count').inner_text() == '74'
    page.screenshot(animations="disabled", path=str(out / '01-inicio.png'), full_page=True)
    for grade, count in [(1,'51'),(2,'65'),(3,'74')]:
        page.locator(f'[data-action="grade"][data-grade="{grade}"]').click()
        assert page.locator('.btn-count').inner_text() == count
    passed('Cumulative grade limits and all four category counts')

    page.locator('[data-action="select-all"]').click()
    assert page.locator('[data-action="start"]').is_disabled()
    page.locator('[data-action="category"][data-category="posiciones"]').click()
    assert page.locator('.btn-count').inner_text() == '13'
    page.locator('[data-action="category"][data-category="pum"]').click()
    assert page.locator('.btn-count').inner_text() == '36'
    page.locator('[data-action="select-all"]').click()
    passed('Group multiselection and disabled start for an empty selection')

    start = time.monotonic()
    page.locator('[data-action="start"]').click()
    question_name = page.locator('.technique-name').inner_text()
    assert page.locator('.question-face').count() == 1
    page.screenshot(animations="disabled", path=str(out / '02-pregunta.png'))
    page.wait_for_timeout(4200)
    assert page.locator('.question-face').count() == 1
    page.wait_for_selector('.diagram-board svg', timeout=2000)
    elapsed = time.monotonic()-start
    assert 4.85 < elapsed < 7.5
    assert page.locator('.technique-name').inner_text() == question_name
    assert page.locator('.diagram-board svg title').text_content().endswith(question_name)
    passed('Automatic reveal after five seconds, retaining the lower name', round(elapsed,2))

    seen = []
    board_heights = {}
    for idx in range(74):
        name = page.locator('.technique-name').inner_text()
        assert name not in seen, f'Repeated technique: {name}'
        seen.append(name)
        if page.locator('.question-face').count():
            page.locator('.name-panel').click()
        assert page.locator('.diagram-board svg').count() == 1, name
        assert page.locator('.diagram-board svg > image').count() == 1, name
        assert page.locator('.answer-caption').inner_text().strip(), name
        board_heights[name] = page.locator('.diagram-board').evaluate('el => el.offsetHeight')
        if idx==0:
            page.locator('[data-action="detail"]').click()
            assert page.locator('.detail-diagram svg').count()==1
            page.locator('[data-action="source"]').click()
            for _ in range(50):
                if page.locator(".source-page").evaluate("e => e.naturalWidth") > 1000:
                    break
                page.wait_for_timeout(100)
            assert page.locator(".source-page").evaluate("e => e.naturalWidth") > 1000
            page.locator('[data-action="zoom-source"]').click()
            assert page.locator('.source-zoom').evaluate('(e)=>e.scrollWidth>e.clientWidth')
            page.evaluate('window.TKDNativeBack()')
            assert page.locator('.detail-diagram').count()==1
            page.locator('[data-action="close-modal"]').click()
        page.locator('[data-action="answer"][data-known="'+('false' if idx==0 else 'true')+'"]').click()
    assert page.locator('.summary-metrics strong').all_text_contents()==['74','73','1']
    passed('All 74 cards have their illustration; shuffle has no repeats; ratings and totals', len(seen))
    assert min(board_heights.values()) > 0 and len(set(board_heights.values())) == 1, board_heights
    passed('All 74 practice cards use one board height at 393 × 800', next(iter(board_heights.values())))
    passed('Details, original PDF page, zoom and native Back navigation')
    page.locator('[data-action="retry-session"]').click()
    assert page.locator('.practice-heading small').inner_text()=='1 de 1'
    assert page.locator('.technique-name').inner_text()==seen[0]
    page.locator('.name-panel').click()
    page.locator('[data-known="true"]').click()
    assert page.locator('.summary-metrics strong').all_text_contents()==['1','1','0']
    passed('Retry only the cards marked for review')

    page.locator('[data-action="home"]').first.click()
    page.reload()
    assert '74' in page.locator('.hero-stat').nth(1).inner_text()
    assert not page.locator('[data-action="start-review"]').is_visible()
    page.locator('[data-action="start"]').click()
    pause_name=page.locator('.technique-name').inner_text()
    page.wait_for_timeout(1000)
    page.locator('[data-action="pause"]').click()
    page.wait_for_timeout(4300)
    assert page.locator('.question-face').count()==1
    assert page.locator('#pause-layer').count()==1
    page.locator('#pause-layer [data-action="pause"]').click()
    page.wait_for_timeout(800)
    page.evaluate("window.dispatchEvent(new Event('tkd:pause'))")
    page.wait_for_timeout(4300)
    assert page.locator('.question-face').count()==1
    page.evaluate("window.dispatchEvent(new Event('tkd:resume'))")
    page.wait_for_timeout(600)
    page.locator('[data-action="exit"]').click()
    assert page.locator('[data-action="resume"]').count()==1
    page.reload()
    page.locator('[data-action="settings"]').click()
    page.locator('#modal-root [data-action="delay"][data-delay="0"]').click()
    page.locator('[data-action="close-modal"]').click()
    page.locator('[data-action="resume"]').click()
    assert page.locator('.technique-name').inner_text()==pause_name
    assert page.locator('.question-face').count()==1
    page.wait_for_selector('.diagram-board svg', timeout=4500)
    passed('Manual pause, Android lifecycle pause and resume retain remaining time')
    passed('Session and ratings survive reload; settings do not replace saved sessions')

    page.locator('[data-action="exit"]').click()
    page.locator('[data-action="start"]').click()
    page.wait_for_timeout(5500)
    assert page.locator('.question-face').count()==1
    page.locator('.name-panel').click()
    assert page.locator('.diagram-board svg').count()==1
    passed('Optional manual mode reveals only when tapped')
    page.locator('[data-action="exit"]').click()
    page.locator('[data-action="catalog"]').click()
    page.locator('#search').fill('Jakdari Sogui')
    assert page.locator('.reference-row').count()==1
    page.locator('.reference-row').click()
    assert 'Jakdari' in page.locator('#modal-title').inner_text()
    page.locator('[data-action="close-modal"]').click()
    page.locator('#search').fill('Kumgang Maki')
    page.locator('.reference-row').first.click()
    page.wait_for_selector('.detail-diagram svg[data-ready="true"]')
    page.screenshot(animations="disabled", path=str(out/'04-ficha.png'))
    passed('Searchable catalog with diagrams and source details')

    # Render one deterministic third-dan card for visual checking at several sizes.
    page.evaluate("localStorage.setItem('dojang3.session', JSON.stringify({deck:['pum-19','pum-16'],index:0,answers:[],revealed:true,remainingMs:0,delay:5,grade:3,categories:['pum']}))")
    page.reload()
    page.locator('[data-action="resume"]').click()
    arrows = page.locator('.diagram-board .motion-arrows')
    assert arrows.locator('path').count() > 0
    page.locator('[data-action="toggle-arrows"]').click()
    assert arrows.evaluate("el => getComputedStyle(el).display") == 'none'
    page.locator('[data-action="toggle-arrows"]').click()
    assert arrows.evaluate("el => getComputedStyle(el).display") != 'none'
    page.locator('[data-action="zoom-illustration"]').click()
    page.wait_for_selector('.illustration-zoom svg[data-ready="true"]')
    assert page.locator('.illustration-zoom svg > image').count() == 1
    page.locator('[data-action="zoom-source"]').click()
    assert page.locator('.illustration-zoom').evaluate('(e)=>e.scrollWidth>e.clientWidth')
    page.locator('[data-action="close-modal"]').click()
    passed('Movement arrows toggle independently; full illustration enlarges for hand/foot inspection')
    for width,height in [(393,800),(360,640),(320,568),(800,393),(768,1024)]:
        page.set_viewport_size({'width':width,'height':height})
        page.wait_for_timeout(100)
        metrics=page.evaluate("""(()=>{const n=document.querySelector('.technique-name').getBoundingClientRect(),a=document.querySelector('.practice-actions').getBoundingClientRect(),s=document.querySelector('.stage').getBoundingClientRect();return {width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,nameBottom:n.bottom,nameTop:n.top,actionsBottom:a.bottom,stageHeight:s.height}})()""")
        assert metrics['scrollWidth']<=width+1, metrics
        assert metrics['nameBottom']<height, metrics
        assert metrics['actionsBottom']<=height+1, metrics
        assert metrics['stageHeight']>90, metrics
        if width==393:
            assert metrics['nameTop']>height*.55, metrics
            page.screenshot(animations="disabled", path=str(out/'03-esquema.png'))
        if width==800:
            page.screenshot(animations="disabled", path=str(out/'05-horizontal.png'))
    passed('Portrait, narrow phone, landscape and tablet layouts keep controls visible')
    page.set_viewport_size({'width':320,'height':568})
    page.locator('[data-known="true"]').click()
    assert 'Dangkio Are Pionson' in page.locator('.technique-name').inner_text()
    page.locator('.name-panel').click()
    page.wait_for_selector('.diagram-board svg[data-ready="true"]')
    page.screenshot(animations="disabled", path=str(out/'06-nombre-largo.png'))
    assert page.locator('.practice-actions').bounding_box()['y']+page.locator('.practice-actions').bounding_box()['height']<=569
    passed('Longest technique names remain visible on small screens')

    # Check the settings-only timer in a fresh context without a saved practice.
    timing_context = browser.new_context(viewport={'width':393,'height':800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    timing = timing_context.new_page()
    timing.on('pageerror', lambda e: errors.append(str(e)))
    timing.add_init_script("localStorage.setItem('dojang3.teacher', JSON.stringify('bear'))")
    timing.goto(url)
    panel = timing.locator('#modal-root [data-delay-panel]')
    field = panel.locator('#settings-delay-seconds')
    selected = panel.locator('[data-action="delay"][aria-pressed="true"]')

    def open_timing():
        assert timing.locator('.home').is_visible()
        assert timing.locator('[data-delay-panel], [data-delay-input], [data-action="delay"]').count() == 0
        timing.locator('.home [data-action="settings"]').click()
        assert field.is_visible()

    def close_timing():
        timing.locator('#modal-root [data-action="close-modal"]').click()
        assert field.count() == 0

    open_timing()
    assert field.input_value() == '5'
    assert selected.get_attribute('data-delay') == '5'
    assert 'Para nuevas prácticas' in panel.locator('[data-delay-note]').inner_text()
    for preset in [3,8,10,5]:
        panel.locator(f'[data-action="delay"][data-delay="{preset}"]').click()
        assert field.input_value() == str(preset)
        assert selected.get_attribute('data-delay') == str(preset)
        assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.settings')).delay") == preset
    passed('Only Settings contains timer controls, with a five-second default and working presets')

    field.fill('17')
    assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.settings')).delay") == 17
    assert selected.count() == 0
    timing.reload()
    open_timing()
    assert field.input_value() == '17'
    field.fill('23')
    field.press('Enter')
    close_timing()
    open_timing()
    assert field.input_value() == '23'
    timing.reload()
    open_timing()
    assert field.input_value() == '23'
    passed('Custom seconds persist across reloads and reopening Settings')

    for valid in ['1','60']:
        field.fill(valid)
        assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.settings')).delay") == int(valid)
        assert field.get_attribute('aria-invalid') == 'false'
    for invalid in ['0','61','1.5','']:
        field.fill(invalid)
        field.press('Enter')
        assert field.get_attribute('aria-invalid') == 'true'
        assert panel.locator('[data-delay-error]').is_visible()
        assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.settings')).delay") == 60
        assert timing.evaluate("localStorage.getItem('dojang3.session')") is None
    close_timing()
    open_timing()
    assert field.input_value() == '60'
    field.fill('2')
    assert field.get_attribute('aria-invalid') == 'false'
    assert panel.locator('[data-delay-error]').is_hidden()
    close_timing()
    passed('Custom seconds accept 1 and 60; invalid, fractional or empty values preserve the last valid choice')

    started = time.monotonic()
    timing.locator('[data-action="start"]').click()
    assert timing.locator('#timer-number').inner_text() == '2'
    timing.wait_for_timeout(1000)
    assert timing.locator('.question-face').count() == 1
    timing.wait_for_selector('.diagram-board svg', timeout=2000)
    custom_elapsed = time.monotonic() - started
    assert 1.8 < custom_elapsed < 3.5, custom_elapsed
    passed('A non-preset duration actually reveals the illustration after two seconds', round(custom_elapsed,2))

    timing.locator('[data-action="exit"]').click()
    open_timing()
    panel.locator('[data-action="delay"][data-delay="0"]').click()
    assert field.input_value() == ''
    assert selected.get_attribute('data-delay') == '0'
    timing.reload()
    open_timing()
    assert selected.get_attribute('data-delay') == '0'
    close_timing()
    timing.locator('[data-action="start"]').click()
    assert timing.locator('.manual-glyph').count() == 1
    timing.wait_for_timeout(2200)
    assert timing.locator('.question-face').count() == 1
    timing.locator('.name-panel').click()
    assert timing.locator('.diagram-board svg').count() == 1
    passed('Manual mode chosen in Settings persists and reveals only when tapped')

    timing.locator('[data-action="exit"]').click()
    open_timing()
    field.fill('60')
    close_timing()
    timing.locator('[data-action="start"]').click()
    timing.wait_for_timeout(350)
    timing.locator('[data-action="pause"]').click()
    stored = timing.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))")
    assert stored['delay'] == 60 and stored['remainingMs'] > 57000, stored
    timing.locator('#pause-layer [data-action="exit"]').click()
    open_timing()
    field.fill('7')
    assert 'guardada mantiene 60 s' in panel.locator('[data-delay-note]').inner_text()
    before_reload = timing.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))")
    timing.reload()
    open_timing()
    assert field.input_value() == '7'
    assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))") == before_reload
    timing.screenshot(animations='disabled', path=str(out/'08-tiempo-personalizado.png'), full_page=True)
    close_timing()
    timing.locator('[data-action="resume"]').click()
    assert int(timing.locator('#timer-number').inner_text()) > 55
    timing.locator('[data-action="pause"]').click()
    resumed = timing.evaluate("JSON.parse(localStorage.getItem('dojang3.session'))")
    assert resumed['delay'] == 60 and resumed['remainingMs'] > 55000, resumed
    assert 0 <= before_reload['remainingMs'] - resumed['remainingMs'] < 2000
    timing.locator('#pause-layer [data-action="exit"]').click()
    timing.locator('[data-action="start"]').click()
    assert timing.locator('#timer-number').inner_text() == '7'
    assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.session')).delay") == 7
    passed('A saved 60-second countdown resumes beyond ten seconds; only a new session uses the changed preference')

    timing.locator('[data-action="exit"]').click()
    # Simulate the settings/progress format written by release 1.1.1.
    old_progress = {'def-14': {'seen':3,'known':1,'review':2,'status':'review','lastAt':123456}}
    timing.evaluate("v => {localStorage.setItem('dojang3.progress',JSON.stringify(v));localStorage.setItem('dojang3.settings',JSON.stringify({grade:2,categories:['defensas'],delay:8,arrows:false}));}", old_progress)
    timing.reload()
    assert timing.locator('[data-action="grade"][aria-pressed="true"]').get_attribute('data-grade') == '2'
    assert timing.locator('[data-action="category"][aria-pressed="true"]').count() == 1
    assert timing.evaluate("JSON.parse(localStorage.getItem('dojang3.progress'))") == old_progress
    timing.locator('[data-action="about"]').click()
    assert timing.locator('#modal-root .eyebrow').text_content() == f'Dojang · versión {VERSION}'
    timing.locator('#modal-root [data-action="close-modal"]').click()
    open_timing()
    assert field.input_value() == '8'
    for width,height in [(320,568),(393,800),(800,393)]:
        timing.set_viewport_size({'width':width,'height':height})
        panel.scroll_into_view_if_needed()
        assert timing.evaluate('document.documentElement.scrollWidth') <= width+1
        bounds = panel.bounding_box()
        assert bounds['x'] >= 0 and bounds['x'] + bounds['width'] <= width+1, bounds
        controls = panel.locator('.timing-options button, .timing-number').all()
        assert len(controls) == 6
        for control in controls:
            box = control.bounding_box()
            assert box['height'] >= 44 and box['x'] >= bounds['x'] and box['x']+box['width'] <= bounds['x']+bounds['width']+1, box
    passed('Previous settings and progress remain intact; timing controls fit narrow and landscape phones')
    timing_context.close()

    assert not errors, errors
    passed('No JavaScript exceptions during all interactions')
    browser.close()
server.shutdown()
(out/'ui-verification.json').write_text(json.dumps({'appVersion':VERSION,'checks':checks,'javascriptErrors':errors,'validation':'Chromium browser; not an Android device/emulator'},ensure_ascii=False,indent=2))
print('ALL',len(checks),'CHECKS PASSED',flush=True)
