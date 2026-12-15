"""Build VectorStudio-Dreamstime-Installer-v<version>.zip, laid out like the ESP Helper installer:

VectorStudio_Dreamstime_Installer/
    Install.bat                      double-click this
    installer.ps1                    signs with Mozilla (free) / Developer Edition / quick test
    README.txt
    vector-studio-dreamstime.xpi     unsigned add-on (installer.ps1 rebuilds it from extension/)
    extension/                       the add-on's files

Usage: python extensions/make_installer.py [output folder, default dist]
"""
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.join(HERE, "dreamstime")
INST = os.path.join(HERE, "installer")
TOP = "VectorStudio_Dreamstime_Installer"


def ext_files():
    for root, dirs, files in os.walk(EXT):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(root, f)
            yield p, os.path.relpath(p, EXT).replace(os.sep, "/")


def crlf(path):
    with open(path, "rb") as fh:
        data = fh.read().replace(b"\r\n", b"\n")
    return data.replace(b"\n", b"\r\n")


def build(out_dir):
    with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    os.makedirs(out_dir, exist_ok=True)
    xpi = os.path.join(out_dir, "vector-studio-dreamstime.xpi")
    with zipfile.ZipFile(xpi, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in ext_files():
            z.write(p, rel)
    out = os.path.join(out_dir, f"VectorStudio-Dreamstime-Installer-v{version}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("Install.bat", "installer.ps1", "README.txt"):
            z.writestr(f"{TOP}/{name}", crlf(os.path.join(INST, name)))
        z.write(xpi, f"{TOP}/vector-studio-dreamstime.xpi")
        for p, rel in ext_files():
            z.write(p, f"{TOP}/extension/{rel}")
    os.remove(xpi)
    return out


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "dist"))
