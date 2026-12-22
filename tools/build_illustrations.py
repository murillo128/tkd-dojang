#!/usr/bin/env python3
"""Package the reviewed per-technique artwork and references for offline use."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / 'data/catalog.json').read_text())
OLD = json.loads((ROOT / 'data/technique-details.json').read_text())
overrides_path = ROOT / 'data/illustration-overrides.json'
OVERRIDES = json.loads(overrides_path.read_text()) if overrides_path.exists() else {}
FILES = ['verified-positions-attacks.json', 'verified-defenses.json', 'verified-pum.json']
verified = {}
for name in FILES:
    source = json.loads((ROOT / 'data' / name).read_text())
    if isinstance(source, dict):
        source = source.get('techniques', list(source.values()))
    for row in source:
        verified[row['id']] = row

# Only vetted official publications can appear in the technique cards.
FEDERATIONS = {
    'www.worldtaekwondo.org': 'World Taekwondo',
    'www.fataekwondo.org': 'Federación Andaluza de Taekwondo',
    'www.koreataekwondo.co.kr': 'Korea Taekwondo Association',
}


def source_title(url):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or parsed.netloc not in FEDERATIONS:
        raise ValueError(f'Unsupported federation URL: {url}')
    title = FEDERATIONS[parsed.netloc]
    page = parsed.fragment.removeprefix('page=')
    if parsed.fragment.startswith('page=') and page.isdecimal():
        title += f' · pág. {page}'
    return title


details = {}
missing = []
for technique in CATALOG['techniques']:
    id_ = technique['id']
    v = verified.get(id_)
    asset = ROOT / 'web/images/techniques' / (id_ + '.webp')
    if v is None or not asset.is_file():
        missing.append(id_)
        continue
    previous = OLD[id_]
    refs = v['referenceUrls']
    titles = [source_title(url) for url in refs]
    cues = []
    for key in ['hipsFeet', 'fistsHands', 'contactSurface']:
        value = v.get(key)
        if isinstance(value, list):
            cues.extend(str(x) for x in value if x)
        elif value:
            cues.append(str(value))
    ambiguity = v.get('ambiguity')
    if isinstance(ambiguity, list):
        ambiguity = ' '.join(ambiguity)
    motion = v.get('motionArrow') or {}
    if isinstance(motion, str):
        motion = {'description': motion, 'paths': []}
    row = dict(previous)
    row.update({
        'sourceUrl': refs[0] if refs else '',
        'name': technique['name'],
        'image': 'images/techniques/' + id_ + '.webp',
        'imageSha256': hashlib.sha256(asset.read_bytes()).hexdigest(),
        'standardName': v.get('alias') or previous.get('standardName', ''),
        'description': v.get('shortDescriptionEs') or v.get('finalPoseEs', '').split('. ')[0].rstrip('.') + '.',
        'finalPoseEs': v.get('finalPoseEs', ''),
        'cues': cues,
        'stanceLabel': v.get('stance', ''),
        'camera': v.get('camera', ''),
        'sourceUrls': refs,
        'sourceTitle': titles[0] if titles else '',
        'diagramNote': ambiguity or '',
        'arrows': motion.get('paths', []),
        'movement': motion.get('description', ''),
    })
    if isinstance(row['standardName'], list):
        row['standardName'] = ' / '.join(row['standardName'])
    overrides = OVERRIDES.get(id_, {})
    if {'sourceUrl', 'sourceUrls', 'sourceTitle'}.intersection(overrides):
        raise ValueError(f'Update referenceUrls in the verified file for {id_}, not the art overrides')
    row.update(overrides)
    details[id_] = row

if missing:
    raise SystemExit('Missing verified specifications or illustration assets: ' + ', '.join(missing))
if len(details) != 74:
    raise SystemExit('Expected exactly 74 technique illustrations')
# Keep shared names and descriptions in the base catalog. The second
# layer can override arrow geometry when the two silhouettes differ.
cat = {}
arrows_path = ROOT / 'data/cat-arrows.json'
arrows = json.loads(arrows_path.read_text()) if arrows_path.exists() else {}
if not set(arrows) <= set(details):
    raise SystemExit('Unknown cat technique in ' + str(arrows_path))
for ident in details:
    path = f'images/teachers/cat/{ident}.webp'
    asset = ROOT / 'web' / path
    if not asset.is_file():
        raise SystemExit('Missing cat illustration: ' + ident)
    cat[ident] = {'image': path, 'imageSha256': hashlib.sha256(asset.read_bytes()).hexdigest()}
    if ident in arrows:
        cat[ident]['arrows'] = arrows[ident]
(ROOT / 'web/teacher-cat.js').write_text('window.TKD_CAT_ILLUSTRATIONS = ' + json.dumps(cat, ensure_ascii=False, indent=2) + ';\n')
(ROOT / 'data/illustration-manifest.json').write_text(json.dumps(details, ensure_ascii=False, indent=2) + '\n')
(ROOT / 'web/illustration-data.js').write_text('window.TKD_ILLUSTRATION_DATA = ' + json.dumps(details, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('Packaged', len(details), 'techniques and', len(details) + len(cat), 'illustrations')
