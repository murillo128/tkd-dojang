#!/usr/bin/env python3
"""Verify that Dojang paints each study surface before the student touches it."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

from test_frames import Handler, ROOT, VERSION, inspect_pixels


# The client should show the original illustration even if masking fails or stalls.
FAULTS = {
    'normal': '',
    'lost-load': """document.addEventListener('load', event => {
        if (event.target.localName === 'image' && event.target.closest('mask'))
            event.stopImmediatePropagation();
    }, true);""",
    'no-mask': """CanvasRenderingContext2D.prototype.getImageData = function () {
        throw new DOMException('Pixel read unavailable', 'SecurityError');
    };""",
    'pending-decode': """HTMLImageElement.prototype.decode = () => new Promise(() => {});""",
}


def check(page, board, teacher, ident, fault):
    # Do not click, hover, scroll, resize or take a locator screenshot here.
    # Those actions can cause a repaint that conceals the blank card.
    selector = f'{board} [data-technique="{ident}"][data-teacher-id="{teacher}"]'
    if fault == 'pending-decode':
        # A pending promise must never hold the first painted frame hostage.
        page.wait_for_function("""selector => {
            const image = document.querySelector(selector);
            return image?.complete && image.naturalWidth > 0;
        }""", arg=f'{board} img.pose-original')
        assert page.locator(selector).get_attribute('data-ready') is None
    else:
        ready = 'original' if fault == 'no-mask' else 'true'
        page.locator(f'{selector}[data-ready="{ready}"]').wait_for(state='attached')
    rect = page.locator(board).bounding_box()
    metrics = inspect_pixels(page, [rect[k] for k in ('x', 'y', 'width', 'height')])
    assert metrics['dark'] >= .012 and metrics['warm'] >= .014, (teacher, fault, ident, board, metrics)


def exercise(browser, url, teacher, fault, output):
    page = browser.new_page(viewport={'width': 360, 'height': 738}, reduced_motion='reduce',
                            device_scale_factor=1, is_mobile=True, has_touch=True)
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.add_init_script(FAULTS[fault] + f"""
        localStorage.setItem('dojang3.teacher', JSON.stringify({json.dumps(teacher)}));
        localStorage.setItem('dojang3.session', JSON.stringify({{
            deck:['def-01'], index:0, answers:[], delay:1, remainingMs:1000, revealed:false
        }}));
    """)

    def tap(action):
        page.locator(f'[data-action="{action}"]:visible').tap()

    def visible(board, ident):
        check(page, board, teacher, ident, fault)

    try:
        page.goto(url)
        tap('catalog')
        for ident in ('ata-07', 'pum-22', 'ata-07'):
            page.locator(f'.reference-row[data-id="{ident}"]').tap()
            visible('.detail-diagram', ident)
            arrows = page.locator('.detail-diagram .motion-arrows')
            assert arrows.is_visible()
            tap('toggle-arrows')
            assert not arrows.is_visible()
            visible('.detail-diagram', ident)
            tap('toggle-arrows')
            assert arrows.is_visible()
            if ident == 'pum-22':
                tap('zoom-illustration')
                visible('.illustration-zoom', ident)
                tap('zoom-source')
                assert page.locator('.illustration-zoom').evaluate('e => e.scrollWidth > e.clientWidth')
                tap('zoom-source')
                visible('.illustration-zoom', ident)
            tap('close-modal')
        tap('home')
        tap('settings')
        tap('debug-start')
        visible('.debug-board', 'pos-01')
        tap('debug-ok')
        visible('.debug-board', 'pos-02')
        tap('debug-prev')
        visible('.debug-board', 'pos-01')
        tap('debug-exit')
        tap('close-modal')
        tap('resume')
        assert page.locator('.question-face').is_visible()
        visible('.diagram-board', 'def-01')
        tap('exit')
        tap('resume')
        visible('.diagram-board', 'def-01')
        assert not errors, errors
        print('PASS', teacher, fault, 'catalog, arrows, zoom, review, timer and resume', flush=True)
    except Exception:
        page.screenshot(path=str(output / f'visibility-{teacher}-{fault}.png'))
        raise
    finally:
        page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
    parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
    parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'revision-{VERSION}')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(args.web_root))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=args.browser,
                    args=['--no-sandbox', '--disable-dev-shm-usage'])
                for fault in FAULTS:
                    for teacher in ('bear', 'cat'):
                        exercise(browser, f'http://127.0.0.1:{server.server_port}/', teacher, fault, args.out)
                browser.close()
        finally:
            server.shutdown()
