#!/usr/bin/env python3
"""Verify the signed 1.4.6 package against the frozen 1.4.5 release.

Run after building the final 1.4.6 APK.
This inspects packaged code/resources; it does not emulate Android clipboard or IME.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
import zipfile

from bootstrap_toolchain import ensure_tools
from illustration_assets import CAT_MANIFEST, load_cat_artwork

PROJECT = Path(__file__).resolve().parent.parent
VERSION = '1.4.6'
VERSION_CODE = 19
APP_NAME = 'Dojang'
PREVIOUS_VERSION = '1.4.5'
PREVIOUS_SHA256 = 'a68d9dca9f548b93c32262662040180f263e2f0d63bd5a62ce9a697bb331a8e7'
RELEASE_REPORT = PROJECT / f'qa/release-{VERSION}-verification.json'
CERTIFICATE_SHA256 = '91ba3665a900abb92775725a6b671d89f52e423fd00534e9287883100e26ad8a'
PACKAGE = 'es.sergio.dojang3dan'
PREVIOUS_NATIVE_SOURCE_SHA256 = '705a74270bfd0aeb23e3f5be0565ddbc0c131349758fa1e7ec26c3ac665cb546'
# API 36 stubs list JsonToken constants in a different order. ECJ and D8
# therefore emit a different switch table and branch layout for the same Java.
SDK35_DEX_SHA256 = '315d3624791d26aeb8ba9e805c8a49828ccae8e74668dbc88e3f1613f569122a'
SDK36_DEX_SHA256 = 'ba6a29844bb70742f611353635d7c8a045e7e8a7c7c7148de32511aeb5aa6614'
CLIPBOARD_LABEL = f'"Revisión {APP_NAME}"'
EXPECTED_UI_CHANGES = {'app.js', 'styles.css', 'diagrams.js', 'illustration-data.js'}
TEACHER_NAMES = {'bear': 'Maestro Gomi', 'cat': 'Maestra Nabi'}
DEFERRED = 'pum-10'
FEDERATION_HOSTS = {'www.worldtaekwondo.org', 'www.fataekwondo.org', 'www.koreataekwondo.co.kr'}
REVISED_SOURCE_NOTES = {'pos-01', 'ata-06', 'pum-07', 'pum-09', 'pum-15'}
WT_DEFENSE_PAGES = {'def-01': 61, 'def-03': 62, 'def-02': 63, 'def-07': 64, 'def-05': 65, 'def-06': 66}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def capture(arguments):
    return subprocess.check_output([str(arg) for arg in arguments], text=True)


def check_references(previous, current, old_artwork, artwork):
    # The fallback diagrams have a separate copy of the old source URLs.
    # Compare both the actual drawing code and the data around those fields.
    def diagrams(apk):
        js = apk.read('assets/diagrams.js').decode('utf-8')
        prefix, details = js.split('const DETAILS = ', 1)
        rows, end = json.JSONDecoder().raw_decode(details)
        return rows, (prefix, details[end:])

    old_rows, old_code = diagrams(previous)
    rows, code = diagrams(current)
    assert code == old_code, 'Diagram rendering code changed'
    assert rows.keys() == old_rows.keys() == artwork.keys()
    for ident, row in old_rows.items():
        row.pop('sourceUrl', None)
        assert row == rows[ident], (ident, 'unexpected diagram change')

    wt_rules = next(url.partition('#')[0] for url in old_artwork['pos-02']['sourceUrls']
                    if urlsplit(url).netloc == 'www.worldtaekwondo.org')
    notes, linked = set(), []
    for ident, row in artwork.items():
        before = old_artwork[ident]
        assert row.keys() == before.keys(), (ident, 'unexpected metadata schema')
        changes = {key for key, value in row.items() if value != before[key]}
        if 'diagramNote' in changes:
            notes.add(ident)
        assert changes <= {'sourceUrl', 'sourceUrls', 'sourceTitle', 'diagramNote'}, (ident, changes)
        expected = [url for url in before['sourceUrls'] if urlsplit(url).netloc in FEDERATION_HOSTS]
        if ident in WT_DEFENSE_PAGES:
            expected.append(f'{wt_rules}#page={WT_DEFENSE_PAGES[ident]}')
        urls = row['sourceUrls']
        assert urls == expected, (ident, 'unexpected federation links', urls, expected)
        assert row['sourceUrl'] == (urls[0] if urls else ''), (ident, 'wrong main reference')
        assert bool(row['sourceTitle'].strip()) == bool(urls), (ident, 'wrong reference title')
        assert all(urlsplit(url).scheme == 'https' for url in urls)
        if urls:
            linked.append(ident)
    assert notes == REVISED_SOURCE_NOTES, notes
    assert len(linked) == 34, linked
    return sorted(linked)


def check_launcher_icons(tools, apk, previous, current):
    subprocess.run([sys.executable, PROJECT / 'tools/build_icons.py', '--check'], check=True)
    icons = set()
    for version, elements in ((21, ('vector', 'path')), (26, ('adaptive-icon', 'background', 'foreground')),
                              (33, ('adaptive-icon', 'background', 'foreground', 'monochrome'))):
        for variant in ('ic_launcher', 'ic_launcher_round'):
            name = f'res/mipmap-anydpi-v{version}/{variant}.xml'
            icons.add(name)
            tree = capture([tools / 'aapt', 'dump', 'xmltree', apk, name])
            for element in elements:
                assert f'E: {element} ' in tree, f'{name} lacks {element}'
    files = {name for name in current.namelist() if not name.startswith(('assets/', 'META-INF/'))}
    for layer in ('ic_taegeuk', 'ic_belt', 'ic_dojang_mono'):
        name = f'res/drawable/{layer}.xml'
        tree = capture([tools / 'aapt', 'dump', 'xmltree', apk, name])
        assert 'E: vector ' in tree and 'E: path ' in tree, name
        icons.add(name)
    for name in icons:
        assert current.read(name) == previous.read(name), f'Unexpected launcher change: {name}'
    expected = icons | {'classes.dex', 'resources.arsc', 'AndroidManifest.xml'}
    assert files == expected, files ^ expected
    return sorted(icons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk', type=Path, default=PROJECT / 'dist/Dojang-3-Dan.apk')
    parser.add_argument('--previous-apk', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=RELEASE_REPORT)
    args = parser.parse_args()
    previous_bytes = args.previous_apk.read_bytes()
    apk_bytes = args.apk.read_bytes()
    assert sha256(previous_bytes) == PREVIOUS_SHA256, f'Unexpected {PREVIOUS_VERSION} baseline'
    native_source = (PROJECT / 'android/src/es/sergio/dojang3dan/MainActivity.java').read_bytes()
    assert native_source.count(CLIPBOARD_LABEL.encode()) == 1
    assert sha256(native_source) == PREVIOUS_NATIVE_SOURCE_SHA256, 'Native Java source changed'
    tools = ensure_tools() / 'android-15'
    signed = capture(['java', '-jar', tools / 'lib/apksigner.jar', 'verify',
                      '--verbose', '--print-certs', args.apk])
    certificate = re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-f]+)', signed).group(1)
    assert certificate == CERTIFICATE_SHA256, 'Signing identity changed'
    for scheme in (2, 3):
        assert f'Verified using v{scheme} scheme (APK Signature Scheme v{scheme}): true' in signed
    previous_signed = capture(['java', '-jar', tools / 'lib/apksigner.jar', 'verify',
                               '--print-certs', args.previous_apk])
    assert CERTIFICATE_SHA256 in previous_signed, 'Previous signing certificate differs'
    badging = capture([tools / 'aapt', 'dump', 'badging', args.apk])
    assert f"name='{PACKAGE}' versionCode='{VERSION_CODE}' versionName='{VERSION}'" in badging
    assert f"application-label:'{APP_NAME}'" in badging, 'Application label differs'
    assert "sdkVersion:'24'" in badging and "targetSdkVersion:'36'" in badging
    permissions = capture([tools / 'aapt', 'dump', 'permissions', args.apk])
    assert 'uses-permission' not in permissions, 'Unexpected Android permission'
    subprocess.run([str(tools / 'zipalign'), '-c', '-p', '4', str(args.apk)], check=True)
    native_manifest = capture([tools / 'aapt', 'dump', 'xmltree', args.apk, 'AndroidManifest.xml'])
    for attr in ('icon', 'roundIcon'):
        assert re.search(rf'android:{attr}\([^)]+\)=@0x', native_manifest), attr + ' missing'
    assert re.search(r'windowSoftInputMode[^\n]*0x10', native_manifest), 'adjustResize missing'
    assert re.search(r'usesCleartextTraffic[^\n]*0x0(?:\s|$)', native_manifest), 'Cleartext enabled'
    assert re.search(r'allowBackup[^\n]*0x0(?:\s|$)', native_manifest), 'Backup policy changed'

    artwork = json.loads((PROJECT / 'data/illustration-manifest.json').read_text())
    assert len(artwork) == 74 and DEFERRED in artwork
    image_hashes = {}
    image_dimensions = {}
    web_hashes = {}
    changed_assets = []
    changed_images = []
    changed_metadata = []
    with zipfile.ZipFile(io.BytesIO(previous_bytes)) as previous, zipfile.ZipFile(io.BytesIO(apk_bytes)) as current:
        assert current.testzip() is None
        assert len(current.namelist()) == len(set(current.namelist())), 'Duplicate APK entries'
        launcher_icons = check_launcher_icons(tools, args.apk, previous, current)
        native_dex = current.read('classes.dex')
        assert sha256(previous.read('classes.dex')) == SDK35_DEX_SHA256, 'Unexpected baseline DEX'
        assert sha256(native_dex) == SDK36_DEX_SHA256, 'Unexpected API 36 DEX'
        old_js = previous.read('assets/app.js').decode('utf-8')
        current_js = current.read('assets/app.js').decode('utf-8')
        assert "const KEY = 'dojang3.';" in old_js and "const KEY = 'dojang3.';" in current_js
        assert f"const APP_VERSION = '{VERSION}';" in current_js, 'UI version is stale'
        assert f"const APP_VERSION = '{PREVIOUS_VERSION}';" in old_js
        review_js = current.read('assets/debug-review.js').decode('utf-8')
        assert 'DojangAndroid' in review_js and 'copyReviewJson' in review_js
        assert 'teacherId' in review_js and 'teacherName' in review_js, 'Teacher missing from review'
        path = 'assets/' + CAT_MANIFEST
        assert current.read(path) == previous.read(path), 'Unexpected cat manifest change'
        old_artwork = json.loads(previous.read('assets/illustration-data.js').decode('utf-8')
                                .removeprefix('window.TKD_ILLUSTRATION_DATA = ').strip().removesuffix(';'))
        packaged_artwork = json.loads(current.read('assets/illustration-data.js').decode('utf-8')
                                      .removeprefix('window.TKD_ILLUSTRATION_DATA = ').strip().removesuffix(';'))
        assert packaged_artwork == artwork, 'Bundled illustration data differs from manifest'
        assert set(old_artwork) == set(artwork), 'Technique IDs changed'
        federation_cards = check_references(previous, current, old_artwork, artwork)
        bundled = {name for name in current.namelist()
                   if name.startswith('assets/images/techniques/') and name.endswith('.webp')}
        assert bundled == {'assets/' + row['image'] for row in artwork.values()}
        assert len(bundled) == 74
        # Decode the exact APK image bytes as well as comparing their hashes.
        from PIL import Image
        for ident, row in artwork.items():
            path = 'assets/' + row['image']
            content = current.read(path)
            digest = sha256(content)
            assert digest == row['imageSha256'], ident + ': manifest differs'
            assert digest == sha256((PROJECT / 'web' / row['image']).read_bytes()), ident + ': source differs'
            if content != previous.read(path):
                changed_images.append(ident)
            if row != old_artwork[ident]:
                changed_metadata.append(ident)
            with Image.open(io.BytesIO(content)) as image:
                image.load()
                assert image.format == 'WEBP'
                image_dimensions[ident] = list(image.size)
            image_hashes[ident] = digest
        cat_artwork = load_cat_artwork(lambda name: current.read('assets/' + name), artwork)
        cat_hashes = {ident: row['imageSha256'] for ident, row in cat_artwork.items()}
        cat_dimensions = {}
        for ident, row in cat_artwork.items():
            path = 'assets/' + row['image']
            content = current.read(path)
            if content != previous.read(path):
                changed_images.append('cat/' + ident)
            with Image.open(io.BytesIO(content)) as image:
                image.load()
                assert image.format == 'WEBP' and not image.is_animated, f'Invalid WebP for cat/{ident}'
                assert image.width * 3 == image.height * 2, f'Wrong aspect ratio for cat/{ident}: {image.size}'
                cat_dimensions[ident] = list(image.size)
        assert not changed_images, 'Illustrations changed: ' + str(changed_images)
        assert set(changed_metadata) == set(artwork), 'Expected to clean sources on all 74 cards'
        assert 'arrows' not in cat_artwork['ata-07'], 'Both teachers must use the corrected trajectory'
        old_assets = {name for name in previous.namelist() if name.startswith('assets/') and not name.endswith('/')}
        current_assets = {name for name in current.namelist() if name.startswith('assets/') and not name.endswith('/')}
        source_assets = {'assets/' + path.relative_to(PROJECT / 'web').as_posix(): path
                         for path in (PROJECT / 'web').rglob('*')
                         if path.is_file() and not any(part.startswith('.') for part in path.relative_to(PROJECT / 'web').parts)}
        assert current_assets == set(source_assets), 'Packaged asset set differs from current source'
        for name, path in source_assets.items():
            content = current.read(name)
            assert content == path.read_bytes(), 'Stale bundled asset: ' + name
            web_hashes[name.removeprefix('assets/')] = sha256(content)
            if name not in old_assets or content != previous.read(name):
                changed_assets.append(name.removeprefix('assets/'))
        assert current_assets == old_assets, 'Bundled file list changed'
        missing = EXPECTED_UI_CHANGES - set(changed_assets)
        extra = set(changed_assets) - EXPECTED_UI_CHANGES
        assert not missing and not extra, f'Missing changes: {sorted(missing)}, unexpected: {sorted(extra)}'
        assert not any(name.endswith('.p12') or 'password.txt' in name for name in current.namelist())
        with tempfile.TemporaryDirectory(prefix='dojang-dex-') as directory:
            dex_path = Path(directory) / 'classes.dex'
            dex_path.write_bytes(native_dex)
            dex_dump = capture([tools / 'dexdump', '-a', '-d', dex_path])
        assert dex_dump.count(CLIPBOARD_LABEL) == 1
        assert "name          : 'copyReviewJson'" in dex_dump
        assert "type          : '(Ljava/lang/String;)Z'" in dex_dump
        assert dex_dump.count('VISIBILITY_RUNTIME Landroid/webkit/JavascriptInterface;') == 1, 'Unexpected JS-exposed methods'
        assert 'Landroid/content/ClipboardManager;.setPrimaryClip:' in dex_dump
        for read_api in ('getPrimaryClip', 'getPrimaryClipDescription', 'getText', 'hasPrimaryClip', 'hasText'):
            assert 'Landroid/content/ClipboardManager;.' + read_api + ':' not in dex_dump, 'Clipboard read API included'
        for required in ('DojangAndroid', 'TKDNativeBack', 'appassets.androidplatform.net',
                         "frame-src 'none'; object-src 'none';", 'Landroid/view/WindowInsets$Type;.ime:'):
            assert required in dex_dump, 'Native integration missing: ' + required
        for forbidden in ('runOnUiThread:', 'Ljava/util/concurrent/CountDownLatch;'):
            assert forbidden not in dex_dump, 'Synchronous bridge must not wait for UI thread'

    report = {
        'version': VERSION, 'versionCode': VERSION_CODE, 'package': PACKAGE,
        'apkSha256': sha256(apk_bytes), 'apkBytes': len(apk_bytes),
        'previousVersion': PREVIOUS_VERSION, 'previousApkSha256': PREVIOUS_SHA256,
        'certificateSha256': certificate, 'sameCertificate': True,
        'applicationLabel': APP_NAME, 'launcherIcons': launcher_icons,
        'nativeSourceUnchanged': True, 'nativeSourceSha256': sha256(native_source),
        'nativeDexUnchanged': sha256(native_dex) == SDK35_DEX_SHA256,
        'minSdkVersion': 24, 'targetSdkVersion': 36,
        'nativeDexSha256': sha256(native_dex),
        'storageKeyUnchanged': True, 'localStorageOriginUnchanged': True,
        'illustrationRendererUpdated': 'illustrations.js' in changed_assets,
        'teacherAwareReview': True,
        'authorizedWebAssetChanges': sorted(changed_assets),
        'permissions': [], 'signaturesVerified': ['v2', 'v3'], 'zipAligned': True,
        'imageCount': len(artwork) + len(cat_artwork), 'techniqueCount': len(artwork),
        'teacherImageCounts': {'bear': len(artwork), 'cat': len(cat_artwork)},
        'teacherNames': TEACHER_NAMES,
        'changedImagesSince1_4_5': sorted(changed_images),
        'changedIllustrationCount': len(changed_images),
        'unchangedIllustrationCount': len(artwork) + len(cat_artwork) - len(changed_images),
        'deferredIllustrationsUnchanged': [DEFERRED],
        'federationReferencesOnly': True, 'cardsWithFederationReferences': federation_cards,
        'changedMetadataSince1_4_5': sorted(changed_metadata),
        'allImageHashesMatchManifestAndApk': True, 'allPackagedImagesDecodedWithPillow': True,
        'allWebAssetsMatchPackagedBytes': True,
        'nativeInspection': {
            'clipboardMethodsExposedToJavaScript': ['copyReviewJson(String): boolean'],
            'clipboardWritePresent': True, 'clipboardReadApisAbsent': True,
            'synchronousUiThreadWaitAbsent': True, 'imeInsetsRetained': True,
            'adjustResizeRetained': True, 'nativeBackContractRetained': True,
            'externalRequestsStillRejected': True, 'documentFramesDisabled': True,
        },
        'imageSha256': image_hashes, 'imageDimensions': image_dimensions,
        'catImageSha256': cat_hashes, 'catImageDimensions': cat_dimensions,
        'webAssetSha256': web_hashes,
        'validation': 'Signed APK and source inspection; images decoded from APK bytes with Pillow. No Android device/emulator execution.',
        'nativeRuntimeUntested': ['Clipboard service write on device', 'Android keyboard/insets interaction'],
        'uiTests': 'Tracked separately by the frontend QA report; this script does not claim to run them.',
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('imageSha256', 'imageDimensions', 'catImageSha256',
                                     'catImageDimensions', 'webAssetSha256', 'authorizedWebAssetChanges')},
                     ensure_ascii=False, indent=2))
    print(args.output)


if __name__ == '__main__':
    main()
