#!/usr/bin/env python3
"""Bundle the transcribed syllabus and reference pages for completely offline use."""
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))
assert len(catalog['techniques']) == 74
assert len({t['id'] for t in catalog['techniques']}) == 74
assert all(1 <= t['dan'] <= 3 for t in catalog['techniques'])
(ROOT / 'web/data.js').write_text('window.TKD_DATA = ' + json.dumps(catalog, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
pdf = ROOT / 'data/tkd.pdf'
if pdf.exists():
    doc = fitz.open(pdf)
    (ROOT / 'web/images').mkdir(exist_ok=True)
    for idx, page in enumerate(doc):
        pix = page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4))
        pix.save(str(ROOT / f'web/images/source-{idx+1}.jpg'), jpg_quality=84)
print('Bundled', len(catalog['techniques']), 'techniques.')
