"""Self-updater using GitHub Releases of kefirman9000/vector-studio.

- Installed .exe (PyInstaller build): downloads the new VectorStudio.exe from
  the latest release, then a small batch script swaps it in after the app
  closes and restarts it.
- Running from source: `git pull` when the folder is a git clone, otherwise
  downloads the release source zip and copies it over the app folder.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

from .version import __version__, REPO

API = f"https://api.github.com/repos/{REPO}/releases/latest"
EXE_NAME = "VectorStudio.exe"


def _ver(t):
    t = t.lstrip("vV").split("-")[0]
    out = []
    for p in t.split("."):
        try:
            out.append(int(p))
        except ValueError:
            out.append(0)
    return tuple(out + [0] * (3 - len(out)))


def _get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "VectorStudio-updater",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


MAIN_VERSION_URL = f"https://raw.githubusercontent.com/{REPO}/main/vsg/version.py"
MAIN_ZIP_URL = f"https://github.com/{REPO}/archive/refs/heads/main.zip"


def _main_version():
    """The version number in vsg/version.py on the main branch ('' if it can't be read)."""
    try:
        text = _get(MAIN_VERSION_URL).decode("utf-8", "ignore")
    except Exception:
        return ""
    import re
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', text)
    return m.group(1) if m else ""


def check():
    """Return dict(available, latest, notes, release, channel) or raise on network error.

    The installed .exe updates from GitHub Releases. Running from source also follows the main branch,
    so a newer version pushed there is offered even before a release is published."""
    rel, none_published, err = {}, False, None
    try:
        rel = json.loads(_get(API))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            none_published = True
        else:
            err = e
    except Exception as e:
        err = e
    best = {"available": False, "latest": __version__, "current": __version__, "notes": "", "release": {},
            "channel": "release", "none_published": none_published}
    if rel:
        latest = rel.get("tag_name", "0")
        best.update(latest=latest, notes=rel.get("body") or "", release=rel, available=_ver(latest) > _ver(__version__))
    if not getattr(sys, "frozen", False):
        mv = _main_version()
        if mv and _ver(mv) > _ver(best["latest"] if best["available"] else __version__):
            best.update(available=True, latest=mv, channel="main", notes="Latest code on the main branch.")
        elif not mv and err and not rel:
            raise err
    elif err and not rel:
        raise err
    return best


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def apply(info, log=print):
    """Download and install the release. Returns True if the app should now exit."""
    rel = info["release"]
    if getattr(sys, "frozen", False):
        asset = next((a for a in rel.get("assets", []) if a["name"].lower() == EXE_NAME.lower()), None)
        if not asset:
            raise RuntimeError(f"The latest release has no {EXE_NAME} attached yet.")
        log(f"Downloading {asset['name']} ...")
        data = _get(asset["browser_download_url"], timeout=300)
        cur = sys.executable
        new = cur + ".new"
        with open(new, "wb") as f:
            f.write(data)
        bat = os.path.join(tempfile.gettempdir(), "vectorstudio_update.bat")
        with open(bat, "w") as f:
            f.write("@echo off\r\n"
                    ":wait\r\n"
                    f'tasklist /FI "PID eq {os.getpid()}" | find "{os.getpid()}" >nul && (timeout /t 1 >nul & goto wait)\r\n'
                    f'move /Y "{new}" "{cur}" >nul\r\n'
                    f'start "" "{cur}"\r\n'
                    'del "%~f0"\r\n')
        subprocess.Popen(["cmd", "/c", bat], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    root = app_dir()
    if os.path.isdir(os.path.join(root, ".git")) and shutil.which("git"):
        log("Updating with git pull ...")
        r = subprocess.run(["git", "-C", root, "pull", "--ff-only"], capture_output=True, text=True)
        log(r.stdout.strip() or r.stderr.strip())
        if r.returncode != 0:
            raise RuntimeError("git pull failed: " + r.stderr.strip())
        return True
    log("Downloading source ...")
    data = _get(MAIN_ZIP_URL if info.get("channel") == "main" or not rel.get("zipball_url") else rel["zipball_url"], timeout=300)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        prefix = z.namelist()[0].split("/")[0] + "/"
        for name in z.namelist():
            rel_name = name[len(prefix):]
            if not rel_name or name.endswith("/"):
                continue
            dest = os.path.join(root, rel_name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(name) as src, open(dest, "wb") as out:
                shutil.copyfileobj(src, out)
    return True


def install_requirements(log=print):
    """After a source update: install any new packages listed in requirements.txt (best effort)."""
    if getattr(sys, "frozen", False):
        return
    req = os.path.join(app_dir(), "requirements.txt")
    if not os.path.isfile(req):
        return
    log("Installing requirements ...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", req], capture_output=True, timeout=600,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception as e:
        log(f"Couldn't install requirements ({e}); run run.bat once.")


def restart():
    if getattr(sys, "frozen", False):
        return
    subprocess.Popen([sys.executable] + sys.argv)
