#!/usr/bin/env python3
"""Capture actual Dojang screens using a synthetic practice session and mobile Chromium."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import struct
import threading

from playwright.sync_api import sync_playwright

from test_frames import Handler, ROOT, VERSION, assert_pose

# CSS viewport and device scale. The app itself lays out every view.
PHONE = 360, 640, 3
COVER = 400, 640, 3
SQUARE = 760, 760, 2
WIDE = 720, 540, 2
SMALL = 540, 960, 8 / 3
LARGE = 720, 1280, 2
LANDSCAPE = 960, 540, 2
SETS = {
    'phone': (PHONE,) * 7,
    'foldable': (SQUARE, WIDE, WIDE, COVER, COVER, SQUARE, (540, 864, 2)),
    'tablet-7': (SMALL,) * 7,
    'tablet-10': (LARGE, LANDSCAPE, LANDSCAPE, LARGE, LARGE, LARGE, LARGE),
}
SCENES = {
    '01-gomi': 'Gomi muestra la patada Piochok Chagui. Las flechas señalan el recorrido de la pierna y el giro del pie de apoyo.',
    '02-maestros': 'Puedes elegir al maestro Gomi, un oso, o a la maestra Nabi, una gata. Los dos enseñan las 74 técnicas.',
    '03-inicio': 'Selección del tercer dan y los cuatro grupos de práctica. Puedes empezar una sesión o repasar las fichas pendientes.',
    '04-pregunta': 'El nombre de la técnica y una cuenta atrás te dan tiempo para recordar la postura antes de ver la respuesta.',
    '05-nabi': 'Nabi muestra la defensa Sonnal Momtong Maki. Puedes ampliar la postura, ocultar las flechas o marcarla para repasar.',
    '06-catalogo': 'El buscador del catálogo muestra las técnicas que contienen el término buscado, junto a su grupo y grado.',
    '07-resumen': 'Resumen de la sesión con el número de técnicas practicadas y un botón para repetir solo las pendientes.',
}


def saved_practice(page, teacher, ident, position, *, question=False):
    """Use the app's normal resume path to show a predictable card without changing its code."""
    page.evaluate("""({teacher, ident, position, question}) => {
        const ids = TKD_DATA.techniques.map(t => t.id);
        const deck = ids.filter(x => x !== ident);
        deck.splice(position - 1, 0, ident);
        const answers = deck.slice(0, position - 1).map((id, i) => ({id, known:i % 11 !== 5}));
        localStorage.setItem('dojang3.teacher', JSON.stringify(teacher));
        localStorage.setItem('dojang3.session', JSON.stringify({
            deck, index:position-1, answers, grade:3, revealed:!question,
            remainingMs:question ? 2950 : 0, delay:5, reviewOnly:false
        }));
    }""", dict(teacher=teacher, ident=ident, position=position, question=question))
    page.reload()
    page.locator('[data-action="resume"]').tap()


def capture(browser, url, output, group, scene, viewport):
    width, height, dpr = viewport
    page = browser.new_page(viewport=dict(width=width, height=height), device_scale_factor=dpr,
                            is_mobile=True, has_touch=True, locale='es-ES', reduced_motion='reduce')
    page.set_default_timeout(7000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    file = output / group / (scene + '.png')
    file.parent.mkdir(parents=True, exist_ok=True)
    try:
        page.goto(url)
        assert page.evaluate('TKD_DATA.techniques.length') == 74
        if scene == '02-maestros':
            page.wait_for_function("document.querySelectorAll('.teacher-card canvas').length === 2")
            page.locator('.teacher-card[data-teacher-id="cat"]').tap()
        elif scene in ('03-inicio', '06-catalogo'):
            page.evaluate("""() => {
                const practiced = TKD_DATA.techniques.filter((_,i) => i % 3 !== 2);
                const entries = practiced.map(({id}, i) => {
                    const status = i % 9 === 2 ? 'review' : 'known';
                    return [id, {seen:1, status, known:+(status==='known'), review:+(status==='review')}];
                });
                localStorage.setItem('dojang3.progress', JSON.stringify(Object.fromEntries(entries)));
                localStorage.setItem('dojang3.teacher', JSON.stringify('bear'));
            }""")
            page.reload()
            if scene == '06-catalogo':
                page.locator('[data-action="catalog"]').tap()
                word = {'phone':'Chumok', 'foldable':'Bakat', 'tablet-7':'Jirugui', 'tablet-10':'Sonnal'}[group]
                page.locator('#search').fill(word)
                page.locator('#search').blur()
                assert page.locator('.reference-row').count() >= 5
            else:
                assert page.locator('.category-card[aria-pressed="true"]').count() == 4
        elif scene == '01-gomi':
            saved_practice(page, 'bear', 'pum-08', 26)
            assert_pose(page, '.diagram-board', 'pum-08', 'bear')
        elif scene in ('04-pregunta', '05-nabi'):
            asking = scene == '04-pregunta'
            saved_practice(page, 'cat', 'def-06', 48, question=asking)
            if asking:
                page.wait_for_selector('.question-face')
            else:
                assert_pose(page, '.diagram-board', 'def-06', 'cat')
        elif scene == '07-resumen':
            saved_practice(page, 'cat', 'pum-23', 74)
            page.locator('[data-action="answer"][data-known="true"]').tap()
            page.wait_for_selector('.summary-review')
        else:
            raise ValueError(scene)
        page.evaluate("""async () => {
            await document.fonts.ready;
            await Promise.all([...document.images].map(img => img.decode()));
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        }""")
        page.screenshot(path=str(file), animations='disabled')
        if errors:
            raise RuntimeError(errors)
        with file.open('rb') as f:
            png = f.read(26)
        assert png[:8] == b'\x89PNG\r\n\x1a\n'
        dims = struct.unpack('>IIBB', png[16:26])
        assert dims == (round(width*dpr), round(height*dpr), 8, 2), (file,dims)
        assert file.stat().st_size < 8_000_000
        print(group, scene, dims[:2], flush=True)
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default=os.environ.get('TKD_TEST_BROWSER'))
    parser.add_argument('--web-root', type=Path, default=ROOT / 'web')
    parser.add_argument('--out', type=Path, default=ROOT / 'qa' / f'store-{VERSION}')
    args = parser.parse_args()
    alt = {}
    handler = partial(Handler, directory=str(args.web_root))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=args.browser)
                for group, sizes in SETS.items():
                    for scene, viewport in zip(SCENES, sizes, strict=True):
                        capture(browser, f'http://127.0.0.1:{server.server_port}/', args.out, group, scene, viewport)
                        alt[f'{group}/{scene}.png'] = SCENES[scene]
                browser.close()
        finally:
            server.shutdown()
    assert all(0 < len(s) <= 140 for s in alt.values())
    (args.out / 'alt.json').write_text(json.dumps(alt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
