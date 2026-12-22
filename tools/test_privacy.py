#!/usr/bin/env python3
"""Check that the public policy and the in-app text agree, including offline navigation."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

from test_frames import Handler, ROOT, VERSION


def check_text(page):
    assert page.get_by_role('heading', name='Política de privacidad', exact=True).is_visible()
    article = page.locator('.privacy-policy')
    assert article.is_visible()
    blocks = article.evaluate("""el => Array.from(el.children, node => {
        const copy = node.cloneNode(true);
        for (const link of copy.querySelectorAll('a'))
            link.replaceWith('[' + link.textContent + '](' + link.getAttribute('href') + ')');
        return (node.localName === 'h3' ? '## ' : '') + copy.textContent.trim();
    })""")
    title = page.locator('#modal-title').text_content()
    blocks[0] = f'# {title} de {blocks[0]}'
    assert '\n\n'.join(blocks) == (ROOT / 'PRIVACIDAD.md').read_text(encoding='utf-8').strip()
    assert article.locator('a').get_attribute('href') == 'https://github.com/murillo128/tkd-dojang/issues'
    assert page.locator('.modal-body').evaluate('el => el.scrollWidth <= el.clientWidth + 1')
    assert page.locator('.modal-head').evaluate('el => el.scrollWidth <= el.clientWidth + 1')


def exercise(browser, url, output, width, height):
    page = browser.new_page(viewport=dict(width=width, height=height), is_mobile=True, has_touch=True,
                            device_scale_factor=1, reduced_motion='reduce')
    page.set_default_timeout(5000)
    errors, external = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: external.append(request.url) if request.url.startswith('http')
            and not request.url.startswith(url) else None)
    label = f'{width}x{height}'

    def tap(action):
        page.locator(f'[data-action="{action}"]:visible').tap()

    try:
        page.goto(url)
        page.context.set_offline(True)
        tap('privacy')
        check_text(page)
        assert page.evaluate('TKDNativeBack()')
        assert page.locator('.teacher-chooser').is_visible()
        assert page.evaluate('localStorage.length') == 0
        # Offline here refers to the Android assets, which the test server
        # delivers over loopback. Let the chooser load the next local portrait.
        page.context.set_offline(False)
        tap('confirm-teacher')
        for origin in ('settings', 'about'):
            tap(origin)
            trigger = page.locator('.modal [data-action="privacy"]')
            trigger.scroll_into_view_if_needed()
            modal = page.locator('.modal-body')
            scroll = modal.evaluate('el => el.scrollTop')
            before = page.evaluate('() => ({...localStorage})')
            page.context.set_offline(True)
            if origin == 'settings':
                page.screenshot(path=str(output / f'privacy-link-{label}.png'))
            tap('privacy')
            check_text(page)
            if origin == 'settings':
                page.screenshot(path=str(output / f'privacy-{label}.png'))
            # The contact link may already be visible on a tablet. Check the
            # whole final paragraph can be reached, including its last line.
            modal.evaluate('el => { el.scrollTop = el.scrollHeight; }')
            assert modal.evaluate('''el => {
                const end = el.querySelector('.privacy-policy p:last-child').getBoundingClientRect();
                const clip = el.getBoundingClientRect();
                const link = el.querySelector('a').getBoundingClientRect();
                return end.bottom <= clip.bottom + 1 && link.top >= clip.top - 1;
            }''')
            if origin == 'about':
                page.keyboard.press('Escape')
            else:
                tap('privacy-back')
            assert trigger.evaluate('el => el === document.activeElement')
            assert abs(modal.evaluate('el => el.scrollTop') - scroll) < 2
            assert page.evaluate('() => ({...localStorage})') == before
            page.context.set_offline(False)
            tap('close-modal')
        assert not errors and not external, (errors, external)
        print('PASS', label, 'public text, first launch, settings, information, back and local data')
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
                for size in [(360, 738), (320, 480), (640, 320), (768, 1024)]:
                    exercise(browser, f'http://127.0.0.1:{server.server_port}/', args.out, *size)
                browser.close()
        finally:
            server.shutdown()
