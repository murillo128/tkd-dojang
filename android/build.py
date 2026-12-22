#!/usr/bin/env python3
"""Build and verify a signed, offline Android APK using official Android tooling."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import zipfile
from bootstrap_toolchain import ensure_tools
from illustration_assets import CAT_MANIFEST, load_cat_artwork

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
WEB = PROJECT / "web"
BUILD = HERE / "build"
DIST = PROJECT / "dist"
# Preserve the application ID used by APKs installed from GitHub.
DIRECT_PACKAGE = "es.sergio.dojang3dan"


def run(arguments, **kwargs):
    subprocess.run([str(x) for x in arguments], check=True, **kwargs)


def main():
    if not (WEB / "index.html").is_file():
        raise SystemExit("Missing web/index.html")
    # Refuse to ship a partial image set or a stale development manifest.
    catalog = json.loads((PROJECT / "data/catalog.json").read_text())
    artwork = json.loads((PROJECT / "data/illustration-manifest.json").read_text())
    expected_ids = {row["id"] for row in catalog["techniques"]}
    if len(expected_ids) != 74 or set(artwork) != expected_ids:
        raise SystemExit("Build the complete 74-technique illustration manifest first.")
    for ident, detail in artwork.items():
        image = WEB / detail["image"]
        if not image.is_file() or hashlib.sha256(image.read_bytes()).hexdigest() != detail["imageSha256"]:
            raise SystemExit("Missing or stale illustration asset: " + ident)
    js_data = (WEB / "illustration-data.js").read_text()
    if json.loads(js_data.removeprefix("window.TKD_ILLUSTRATION_DATA = ").strip().removesuffix(";")) != artwork:
        raise SystemExit("illustration-data.js differs from the reviewed manifest.")
    try:
        cat_artwork = load_cat_artwork(lambda name: (WEB / name).read_bytes(), artwork)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cannot package the cat illustrations: {error}") from error
    for tool in ("java", "keytool"):
        if not shutil.which(tool):
            raise SystemExit("Install Java 17+ (java and keytool required).")
    tools = ensure_tools()
    sdk = tools / "android-36" / "android.jar"
    binaries = tools / "android-15"
    if BUILD.exists():
        shutil.rmtree(BUILD)
    for directory in (BUILD / "classes", BUILD / "dex", BUILD / "generated", DIST):
        directory.mkdir(parents=True, exist_ok=True)

    print("Compiling Android resources", flush=True)
    run([binaries / "aapt2", "compile", "--dir", HERE / "res", "-o", BUILD / "resources.zip"])
    run([binaries / "aapt2", "link", "-o", BUILD / "base.apk", "-I", sdk,
         "--manifest", HERE / "AndroidManifest.xml", "--java", BUILD / "generated",
         "--rename-manifest-package", DIRECT_PACKAGE, "--rename-resources-package", DIRECT_PACKAGE,
         "--min-sdk-version", "24", "--target-sdk-version", "36",
         "-A", WEB, BUILD / "resources.zip"])

    print("Compiling Android activity", flush=True)
    sources = sorted((HERE / "src").rglob("*.java"))
    run(["java", "-jar", tools / "ecj.jar", "-source", "1.8", "-target", "1.8",
         "-encoding", "UTF-8", "-nowarn", "-bootclasspath", sdk,
         "-d", BUILD / "classes", *sources])
    with zipfile.ZipFile(BUILD / "classes.jar", "w", zipfile.ZIP_DEFLATED) as jar:
        for path in sorted((BUILD / "classes").rglob("*.class")):
            jar.write(path, path.relative_to(BUILD / "classes").as_posix())
    run(["java", "-cp", binaries / "lib/d8.jar", "com.android.tools.r8.D8", "--release",
         "--min-api", "24", "--lib", sdk, "--output", BUILD / "dex", BUILD / "classes.jar"])
    shutil.copyfile(BUILD / "base.apk", BUILD / "unsigned.apk")
    with zipfile.ZipFile(BUILD / "unsigned.apk", "a", zipfile.ZIP_DEFLATED) as apk:
        apk.write(BUILD / "dex/classes.dex", "classes.dex")
    run([binaries / "zipalign", "-f", "-p", "4", BUILD / "unsigned.apk", BUILD / "aligned.apk"])

    # This project-specific key is retained so a later build can update the installed app.
    keys = HERE / "signing"
    keys.mkdir(exist_ok=True, mode=0o700)
    keystore = keys / "dojang-personal.p12"
    password_file = keys / "password.txt"
    if keystore.exists() and not password_file.exists():
        raise SystemExit("Existing signing key has no password.txt; restore it before building.")
    if not keystore.exists():
        password_file.write_text(secrets.token_urlsafe(32), encoding="utf-8")
        password_file.chmod(0o600)
        run(["keytool", "-genkeypair", "-keystore", keystore, "-storetype", "PKCS12",
             "-alias", "dojang", "-keyalg", "RSA", "-keysize", "3072", "-validity", "10000",
             "-dname", "CN=Dojang 3 Dan,OU=Personal study,O=Local app,C=ES",
             "-storepass:file", password_file, "-keypass:file", password_file, "-noprompt"])
        keystore.chmod(0o600)
    apk = DIST / "Dojang-3-Dan.apk"
    print("Signing and verifying APK", flush=True)
    signer = ["java", "-jar", binaries / "lib/apksigner.jar"]
    run([*signer, "sign", "--ks", keystore, "--ks-key-alias", "dojang",
         "--ks-pass", "file:" + str(password_file),
         "--v1-signing-enabled", "true", "--v2-signing-enabled", "true", "--v3-signing-enabled", "true",
         "--out", apk, BUILD / "aligned.apk"])
    verification = subprocess.check_output([str(x) for x in [*signer, "verify", "--verbose", "--print-certs", apk]], text=True)
    run([binaries / "zipalign", "-c", "-p", "4", apk], stdout=subprocess.DEVNULL)
    badging = subprocess.check_output([str(binaries / "aapt"), "dump", "badging", str(apk)], text=True)
    if f"package: name='{DIRECT_PACKAGE}'" not in badging or f"launchable-activity: name='{DIRECT_PACKAGE}.MainActivity'" not in badging:
        raise RuntimeError("Unexpected direct-install package or launcher")
    permissions = subprocess.check_output([str(binaries / "aapt"), "dump", "permissions", str(apk)], text=True)
    if "uses-permission" in permissions:
        raise RuntimeError("Unexpected Android permission: " + permissions)
    with zipfile.ZipFile(apk) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("APK ZIP integrity failed")
        names = archive.namelist()
        for expected in ("classes.dex", "AndroidManifest.xml", "resources.arsc", "assets/index.html"):
            if expected not in names:
                raise RuntimeError("APK is missing " + expected)
        asset_count = sum(n.startswith("assets/") for n in names)
        expected_images = {"assets/" + detail["image"]
                           for teacher in (artwork, cat_artwork) for detail in teacher.values()}
        bundled_images = {n for n in names if n.startswith(("assets/images/techniques/", "assets/images/teachers/"))
                          and n.endswith(".webp")}
        if bundled_images != expected_images:
            raise RuntimeError("APK does not contain the 74 expected illustrations for each teacher")
        if archive.read("assets/" + CAT_MANIFEST) != (WEB / CAT_MANIFEST).read_bytes():
            raise RuntimeError("Stale cat manifest in the APK")
    report = {
        "file": apk.name, "bytes": apk.stat().st_size,
        "sha256": hashlib.sha256(apk.read_bytes()).hexdigest(),
        "minAndroidApi": 24, "targetAndroidApi": 36, "permissions": [],
        "assets": asset_count, "techniqueIllustrations": len(bundled_images),
        "teacherImageCounts": {"bear": len(artwork), "cat": len(cat_artwork)},
        "signatureVerification": verification.strip(),
        "packageInspection": badging.strip(),
    }
    (DIST / "apk-verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DIST / "Dojang-3-Dan.apk.sha256").write_text(report["sha256"] + "  " + apk.name + "\n", encoding="ascii")
    print(verification.strip())
    print("APK: " + str(apk))
    print("Bytes: " + str(report["bytes"]))
    print("SHA-256: " + report["sha256"])


if __name__ == "__main__":
    main()
