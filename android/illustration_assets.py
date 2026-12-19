"""Verify the second teacher's manifest without evaluating JavaScript."""
import hashlib
import json
import re

CAT_MANIFEST = 'teacher-cat.js'


def load_cat_artwork(read_asset, bear_artwork):
    """Read from web/ or assets/ in the APK and require one cat image per pose."""
    script = read_asset(CAT_MANIFEST).decode('utf-8')
    match = re.fullmatch(r'\s*window\.TKD_CAT_ILLUSTRATIONS\s*=\s*(\{.*\})\s*;?\s*', script, re.S)
    if not match:
        raise ValueError(f'Unexpected format in {CAT_MANIFEST}')
    artwork = json.loads(match.group(1))
    if set(artwork) != set(bear_artwork):
        raise ValueError(f'Cat catalog differs from bear catalog: {sorted(set(artwork) ^ set(bear_artwork))}')
    seen = {row['imageSha256'] for row in bear_artwork.values()}
    for ident, entry in artwork.items():
        path = f'images/teachers/cat/{ident}.webp'
        if entry.get('image') != path:
            raise ValueError(f'Wrong image path for cat/{ident}')
        digest = hashlib.sha256(read_asset(path)).hexdigest()
        if entry.get('imageSha256') != digest:
            raise ValueError(f'Stale image hash for cat/{ident}')
        if digest in seen:
            raise ValueError(f'Duplicate illustration for cat/{ident}')
        seen.add(digest)
    return artwork
