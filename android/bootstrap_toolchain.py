#!/usr/bin/env python3
"""Download the pinned Linux build tools required by build.py; no Gradle needed."""
import hashlib
import os
from pathlib import Path
import urllib.request
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get("TKD_ANDROID_TOOLCHAIN", PROJECT.parent / "android-toolchain"))
PACKAGES = (
    ("https://dl.google.com/android/repository/build-tools_r35_linux.zip", "build-tools.zip",
     "bd3a4966912eb8b30ed0d00b0cda6b6543b949d5ffe00bea54c04c81e1561d88", "android-15/aapt2"),
    ("https://dl.google.com/android/repository/platform-36_r02.zip", "platform-36.zip",
     "37607369a28c5b640b3a7998868d45898ebcb777565a0e85f9acf36f29631d2e", "android-36/android.jar"),
    ("https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.40.0/ecj-3.40.0.jar", "ecj.jar",
     "05cc22a24e7982970f63a405fc6c820bc80b806f27f3c5a6236fc475f8f7152b", "ecj.jar"),
)


def ensure_tools():
    TOOLS.mkdir(parents=True, exist_ok=True)
    for url, filename, digest, marker in PACKAGES:
        if (TOOLS / marker).exists():
            continue
        archive = TOOLS / filename
        if not archive.exists() or hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            print("Downloading " + filename, flush=True)
            temporary = archive.with_suffix(archive.suffix + ".download")
            urllib.request.urlretrieve(url, temporary)
            if hashlib.sha256(temporary.read_bytes()).hexdigest() != digest:
                temporary.unlink(missing_ok=True)
                raise RuntimeError("Checksum mismatch: " + filename)
            temporary.replace(archive)
        if filename.endswith(".zip"):
            with zipfile.ZipFile(archive) as content:
                for member in content.infolist():
                    destination = (TOOLS / member.filename).resolve()
                    if not destination.is_relative_to(TOOLS.resolve()):
                        raise RuntimeError("Unsafe archive path")
                content.extractall(TOOLS)
    for filename in ("aapt", "aapt2", "zipalign", "d8", "apksigner", "dexdump"):
        (TOOLS / "android-15" / filename).chmod(0o755)
    return TOOLS


if __name__ == "__main__":
    print(ensure_tools())
