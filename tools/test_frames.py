#!/usr/bin/env python3
"""Check rendered pixels, figure visibility and layout of actual study cards."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import threading
from xml.etree import ElementTree

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VERSION = ElementTree.parse(ROOT / 'android/AndroidManifest.xml').getroot().attrib[
    '{http://schemas.android.com/apk/res/android}versionName']
IMAGE_DIRS = {'bear': 'images/techniques', 'cat': 'images/teachers/cat'}
SIZES = [(393, 800), (320, 568), (360, 640), (360, 740), (412, 915),
         (540, 320), (640, 320), (800, 393), (768, 1024)]
WHITE = (255, 255, 255)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def assert_pose(page, container, ident=None, teacher='bear'):
    """Verify the original WebP and its white-background layer for the same pose."""
    frame = page.locator(f'{container} .pose-frame')
    svg = frame.locator(':scope > svg.technique-illustration[data-ready="true"]')
    svg.wait_for(state='visible', timeout=5000)
    if ident is None:
        ident = svg.get_attribute('data-technique')
    assert svg.get_attribute('data-technique') == ident
    assert svg.get_attribute('data-teacher-id') == teacher, (teacher, ident)
    image = frame.locator(':scope > img.pose-original')
    assert image.is_visible(), (teacher, ident)
    assert image.get_attribute('src') == f'{IMAGE_DIRS[teacher]}/{ident}.webp', (teacher, ident)
    assert frame.locator(':scope > canvas.pose-composite').is_visible(), (teacher, ident)


def inspect_pixels(page, rect):
    """Sample both sides of each original image boundary, plus the outer frame."""
    screen = Image.open(io.BytesIO(page.screenshot(animations='disabled'))).convert('RGB')
    x, y, w, h = rect
    width = min(w, h * 2 / 3)
    height = width * 1.5
    left, top = x+(w-width)/2, y+(h-height)/2
    samples = set()
    for i in range(10, 91):
        for dx in (x+3, left+2, left+width-3, x+w-4):
            samples.add((int(dx), int(top+i*height/100)))
        for dy in (y+3, top+2, top+height-3, y+h-4):
            samples.add((int(left+i*width/100), int(dy)))
    errors = [(point, screen.getpixel(point)) for point in samples if screen.getpixel(point) != WHITE]
    # The teacher and uniform must be painted. The label and arrows alone
    # cannot meet both thresholds if the artwork failed to load.
    pixels = [screen.getpixel((i, j)) for i in range(int(left)+5, int(left+width)-5, 3)
              for j in range(int(top)+22, int(top+height)-5, 3)]
    dark = sum(max(rgb) < 160 for rgb in pixels) / len(pixels)
    warm = sum(r > g+35 and g > b+7 for r, g, b in pixels) / len(pixels)
    return dict(samples=len(samples), offWhite=len(errors), firstErrors=errors[:5],
                dark=round(dark, 4), warm=round(warm, 4))


MEASURE = """debug => {
  const box = document.querySelector(debug ? '.debug-board': '.diagram-board');
  const pose = box.querySelector('.pose-frame');
  const svg = pose.querySelector('svg.technique-illustration');
  const composite = pose.querySelector('canvas.pose-composite');
  const title = document.querySelector(debug ? '.debug-technique-name':'.technique-name');
  const caption = document.querySelector(debug ? '.debug-caption':'.answer-caption');
  const controls = document.querySelector(debug ? '.debug-actions':'.practice-actions');
  const range = document.createRange();
  range.selectNodeContents(title);
  const a = range.getBoundingClientRect(), b = title.getBoundingClientRect();
  const r = box.getBoundingClientRect();
  return {id:svg.dataset.technique, teacher:svg.dataset.teacherId,
          src:pose.querySelector('img.pose-original').getAttribute('src'),
          compositeVisible:!!(composite?.offsetWidth && composite.offsetHeight),
          frame:[r.x,r.y,r.width,r.height],
          background:getComputedStyle(box).backgroundColor,
          captionOverflow:caption.scrollHeight-caption.clientHeight,
          titleOverflow:Math.max(b.top-a.top, a.bottom-b.bottom, b.left-a.left, a.right-b.right),
          controlsOverflow:controls.getBoundingClientRect().bottom-innerHeight};
}"""


def run(browser, url, output, teacher='bear'):
    report, failures = {'appVersion': VERSION, 'teacherId': teacher}, []
    suffix = '' if teacher == 'bear' else '-' + teacher
    for debug in (False, True):
        mode = 'review' if debug else 'practice'
        frames, pixels = {}, {}
        for w, h in SIZES:
            key = f'{w}x{h}'
            page = browser.new_page(viewport=dict(width=w, height=h), is_mobile=True,
                                    has_touch=True, device_scale_factor=1, reduced_motion='reduce')
            page.on('pageerror', lambda error: failures.append(str(error)))
            page.set_default_timeout(5000)
            # Some arrows deliberately extend into the margin. Test the ground
            # and the figure alone here, and the paths in verify_packaged_cards.
            page.add_init_script(f"""
                localStorage.setItem('dojang3.teacher', JSON.stringify({json.dumps(teacher)}));
                localStorage.setItem('dojang3.settings', '{{"arrows":false}}');
            """)
            page.goto(url)
            deck = page.evaluate('TKD_DATA.techniques.map(t => t.id)')
            assert len(set(deck)) == len(deck) == 74
            if debug:
                page.locator('[data-action="settings"]').click()
                page.locator('[data-action="debug-start"]').click()
            else:
                page.evaluate("""deck=>localStorage.setItem('dojang3.session',JSON.stringify(
                  {deck,index:0,answers:[],revealed:true,delay:0,remainingMs:0,reviewOnly:false}))""", deck)
                page.reload()
                page.locator('[data-action="resume"]').click()
            for index, ident in enumerate(deck):
                if index:
                    page.evaluate("""debug => {
                      if(debug) document.querySelector('[data-action="debug-ok"]').click();
                      else {
                        document.querySelector('[data-known="true"]').click();
                        document.querySelector('.name-panel').click();
                      }
                    }""", debug)
                page.wait_for_function("""() => document.querySelector(
                    '.debug-board svg.technique-illustration, .diagram-board svg.technique-illustration')
                    ?.dataset.ready === 'true'""")
                result = page.evaluate(MEASURE, debug)
                assert result['id'] == ident and result['teacher'] == teacher, (mode, key, ident, result)
                assert result['src'] == f'{IMAGE_DIRS[teacher]}/{ident}.webp', (mode, key, ident, result)
                assert result['compositeVisible'], (mode, key, ident, result)
                frame = frames.setdefault(key, result['frame'])
                if (frame != result['frame'] or frame[3] < 90 or
                        result['background'] != 'rgb(255, 255, 255)' or
                        max(result[k] for k in ('captionOverflow','titleOverflow','controlsOverflow')) > 1):
                    failures.append([mode, key, result])
                if (w, h) == SIZES[0]:
                    stats = pixels[ident] = inspect_pixels(page, frame)
                    if stats['offWhite'] or stats['dark'] < .012 or stats['warm'] < .014:
                        failures.append([mode, ident, stats])
                        page.screenshot(path=str(output / f'frame{suffix}-{mode}-{ident}.png'))
            page.close()
            print(teacher, mode, key, len(deck), 'cards', len(failures), 'issues so far', flush=True)
        report[mode] = dict(frames=frames, cards=pixels)
    report['failures'] = failures
    (output / f'frame-verification{suffix}.json').write_text(json.dumps(report, indent=2))
    assert not failures, (len(failures), failures[:3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
    parser.add_argument('--web-root', type=Path, default=ROOT/'web')
    parser.add_argument('--teacher', choices=tuple(IMAGE_DIRS), default='bear')
    parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(args.web_root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=args.browser, args=['--no-sandbox','--disable-dev-shm-usage'])
            run(browser, f'http://127.0.0.1:{server.server_port}/', args.out, args.teacher)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
