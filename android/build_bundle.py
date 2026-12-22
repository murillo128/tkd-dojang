#!/usr/bin/env python3
"""Build the Google Play variant with the verified APK's code and offline assets."""
import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

from bootstrap_toolchain import ensure_tools
from build import DIST, HERE, WEB, run

BUNDLETOOL = "bundletool-all-1.18.2.jar"
URL = "https://github.com/google/bundletool/releases/download/1.18.2/" + BUNDLETOOL
SHA256 = "378b5434cd1378bef6b2bc527b8c7f0ff2584b273830335bce54d6d0813c8584"
ANDROID = "{http://schemas.android.com/apk/res/android}"
PLAY_PACKAGE = "com.murillo.dojang"


def bundletool(tools):
    jar = tools / BUNDLETOOL
    if not jar.exists() or hashlib.sha256(jar.read_bytes()).hexdigest() != SHA256:
        with TemporaryDirectory(dir=tools) as work:
            temp = Path(work) / BUNDLETOOL
            urllib.request.urlretrieve(URL, temp)
            if hashlib.sha256(temp.read_bytes()).hexdigest() != SHA256:
                raise RuntimeError("Unexpected bundletool checksum")
            temp.replace(jar)
    return ["java", "-jar", jar]


def make_module(apk, proto, module):
    # Link resources for Play separately. Only the DEX and assets come from
    # the direct-install APK, which has a different application ID.
    paths = {"AndroidManifest.xml": "manifest/AndroidManifest.xml",
             "resources.pb": "resources.pb"}
    with zipfile.ZipFile(proto) as src, zipfile.ZipFile(module, "w") as dst:
        for name in src.namelist():
            if name not in paths and not name.startswith("res/"):
                raise ValueError(f"Unexpected resource entry: {name}")
            dst.writestr(paths.get(name, name), src.read(name))
        with zipfile.ZipFile(apk) as direct:
            dst.writestr("dex/classes.dex", direct.read("classes.dex"))
            for name in direct.namelist():
                if name.startswith("assets/"):
                    dst.writestr(name, direct.read(name))


def verify_bundle(tool, bundle, apk, manifest):
    run([*tool, "validate", f"--bundle={bundle}"])
    root = ET.fromstring(subprocess.check_output([*tool, "dump", "manifest", f"--bundle={bundle}"]))
    if root.attrib["package"] != PLAY_PACKAGE:
        raise RuntimeError("Bundle has the wrong Google Play application ID")
    activity = root.find("application/activity")
    if activity is None or activity.get(ANDROID + "name") != "es.sergio.dojang3dan.MainActivity":
        raise RuntimeError("Launcher must reference the fully qualified Java activity")
    for field in ("package", ANDROID + "versionCode", ANDROID + "versionName"):
        if root.attrib[field] != manifest.attrib[field]:
            raise RuntimeError(f"Bundle does not match AndroidManifest.xml ({field})")
    if root.find("uses-sdk").attrib != manifest.find("uses-sdk").attrib or root.findall("uses-permission"):
        raise RuntimeError("Unexpected Android API level or permissions in the bundle")
    with zipfile.ZipFile(apk) as src, zipfile.ZipFile(bundle) as dst:
        if dst.testzip() or dst.read("base/dex/classes.dex") != src.read("classes.dex"):
            raise RuntimeError("Invalid bundle archive or changed Android code")
        assets = {name for name in src.namelist() if name.startswith("assets/")}
        if assets != {name.removeprefix("base/") for name in dst.namelist() if name.startswith("base/assets/")}:
            raise RuntimeError("APK and bundle have different asset lists")
        for name in assets:
            data = src.read(name)
            if dst.read("base/" + name) != data or (WEB / name.removeprefix("assets/")).read_bytes() != data:
                raise RuntimeError(f"Stale or changed asset: {name}")
    print(f"Verified {PLAY_PACKAGE}, Android code and all {len(assets)} web assets.")


def main():
    apk = DIST / "Dojang-3-Dan.apk"
    key = HERE / "signing" / "dojang-personal.p12"
    password = HERE / "signing" / "password.txt"
    if not all(path.is_file() for path in (apk, key, password)):
        raise SystemExit("Restore the signing credentials and run android/build.py first.")
    manifest = ET.parse(HERE / "AndroidManifest.xml").getroot()
    output = DIST / f"Dojang-{manifest.attrib[ANDROID + 'versionName']}-{PLAY_PACKAGE}.aab"
    tools = ensure_tools()
    binaries = tools / "android-15"
    store = ["-keystore", key, "-storetype", "PKCS12", "-storepass:file", password]
    apk_info = subprocess.check_output(["java", "-jar", binaries / "lib/apksigner.jar",
                                        "verify", "--print-certs", apk], text=True)
    fingerprints = re.findall(r"certificate SHA-256 digest: ([0-9a-f]{64})", apk_info)
    cert = subprocess.check_output(["keytool", "-exportcert", *store, "-alias", "dojang"])
    if fingerprints != [hashlib.sha256(cert).hexdigest()]:
        raise RuntimeError("The signing certificate does not match the APK")

    tool = bundletool(tools)
    signer = (["jarsigner"] if shutil.which("jarsigner") else
              ["java", "--module", "jdk.jartool/sun.security.tools.jarsigner.Main"])
    with TemporaryDirectory(dir=DIST) as work:
        proto, module, unsigned, signed = (Path(work) / name for name in
                                           ("proto.apk", "base.zip", "unsigned.aab", "signed.aab"))
        resources = Path(work) / "resources.zip"
        run([binaries / "aapt2", "compile", "--dir", HERE / "res", "-o", resources])
        run([binaries / "aapt2", "link", "--proto-format", "-o", proto,
             "-I", tools / "android-36/android.jar", "--manifest", HERE / "AndroidManifest.xml", resources])
        make_module(apk, proto, module)
        run([*tool, "build-bundle", f"--modules={module}", f"--output={unsigned}"])
        run([*signer, *store, "-signedjar", signed, unsigned, "dojang"])
        run([*signer, "-verify", "-strict", *store, signed, "dojang"])
        verify_bundle(tool, signed, apk, manifest)
        signed.replace(output)
    print("AAB:", output)
    print("SHA-256:", hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
