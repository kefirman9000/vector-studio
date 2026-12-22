"""Wallpapers: any design rendered at an exact screen size, set as the desktop wallpaper, or sent to a phone.

DEVICES      - common desktop, phone and tablet screen sizes (plus this computer's screen, found at run time)
make()       - render a design at an exact pixel size (the design is drawn at a large size with the same shape,
               so line weights and detail look the same as in the stock files, then rasterized to fit)
set_desktop() - make an image file the desktop wallpaper (Windows, macOS, GNOME/KDE on Linux)
PhoneShare   - serve one image over the local network so a phone on the same Wi-Fi can open and save it,
               with a QR code to scan (the qrcode package when installed; otherwise the address is shown to type in)
"""
import os
import socket
import sys
import threading

DEVICES = [
    ("desktop", "Full HD 1920 x 1080", 1920, 1080),
    ("desktop", "QHD 2560 x 1440", 2560, 1440),
    ("desktop", "4K UHD 3840 x 2160", 3840, 2160),
    ("desktop", "Ultrawide 3440 x 1440", 3440, 1440),
    ("desktop", "MacBook 2880 x 1800", 2880, 1800),
    ("desktop", "Dual monitor 3840 x 1080", 3840, 1080),
    ("phone", "iPhone 15 / 16 1179 x 2556", 1179, 2556),
    ("phone", "iPhone Pro Max 1290 x 2796", 1290, 2796),
    ("phone", "iPhone SE 750 x 1334", 750, 1334),
    ("phone", "Android 1080 x 2400", 1080, 2400),
    ("phone", "Android QHD 1440 x 3200", 1440, 3200),
    ("phone", "Pixel 1080 x 2424", 1080, 2424),
    ("tablet", "iPad 2048 x 2732", 2048, 2732),
    ("tablet", "iPad landscape 2732 x 2048", 2732, 2048),
    ("tablet", "Android tablet 1600 x 2560", 1600, 2560),
]
ICON = {"desktop": "🖥", "phone": "📱", "tablet": "▭", "screen": "🖥"}


def screen_size():
    """This computer's main screen in real pixels (ignoring display scaling), or None if it can't be read."""
    try:
        if sys.platform == "win32":
            import ctypes
            user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
            dc = user32.GetDC(0)
            w, h = gdi32.GetDeviceCaps(dc, 118), gdi32.GetDeviceCaps(dc, 117)   # DESKTOPHORZRES, DESKTOPVERTRES
            user32.ReleaseDC(0, dc)
            if w > 0 and h > 0:
                return int(w), int(h)
    except Exception:
        pass
    try:
        import tkinter as tk
        r = tk._default_root
        if r is not None:
            sc = float(r.tk.call("tk", "scaling")) / (96 / 72)
            return int(r.winfo_screenwidth() * max(1.0, sc)), int(r.winfo_screenheight() * max(1.0, sc))
    except Exception:
        pass
    return None


def devices():
    """[(kind, label, W, H)] with this screen first when it can be read."""
    out = list(DEVICES)
    s = screen_size()
    if s:
        out.insert(0, ("screen", f"This screen {s[0]} x {s[1]}", s[0], s[1]))
    return out


def label(d):
    return f"{ICON.get(d[0], '')} {d[1]}"


def design_size(W, H, long_side=4800):
    """The size to draw a design at for a W x H screen: the same shape, with the long side at long_side."""
    k = long_side / max(W, H)
    return max(1000, round(W * k)), max(1000, round(H * k))


def make(mod, style, seed, W, H, mood="random", season=None, params=None):
    """The design (style, seed) as a W x H RGB image."""
    from . import batch, params as P
    from .export import render
    dw, dh = design_size(W, H)
    doc, info, meta = batch.make_one(mod, style, seed, dw, dh, mood, season, params or P.RenderParams())
    img = render(doc, max(W, H), supersample=4).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H))
    return img, meta


def wallpaper_dir():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    d = os.path.join(base, "VectorStudio", "wallpapers")
    os.makedirs(d, exist_ok=True)
    return d


def set_desktop(path):
    """Make the image at path the desktop wallpaper, filling the screen. -> (ok, message)"""
    path = os.path.abspath(path)
    try:
        if sys.platform == "win32":
            import ctypes
            import winreg
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_SET_VALUE) as k:
                    winreg.SetValueEx(k, "WallpaperStyle", 0, winreg.REG_SZ, "10")    # Fill
                    winreg.SetValueEx(k, "TileWallpaper", 0, winreg.REG_SZ, "0")
            except OSError:
                pass
            ok = ctypes.windll.user32.SystemParametersInfoW(20, 0, path, 3)       # SPI_SETDESKWALLPAPER, update + broadcast
            return (bool(ok), "Desktop wallpaper set." if ok else "Windows refused to change the wallpaper.")
        if sys.platform == "darwin":
            import subprocess
            script = f'tell application "System Events" to tell every desktop to set picture to "{path}"'
            r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
            return (r.returncode == 0, "Desktop wallpaper set." if r.returncode == 0 else (r.stderr.strip() or "macOS refused."))
        import subprocess
        uri = "file://" + path
        done = False
        for key in ("picture-uri", "picture-uri-dark"):
            r = subprocess.run(["gsettings", "set", "org.gnome.desktop.background", key, uri], capture_output=True)
            done = done or r.returncode == 0
        if done:
            return True, "Desktop wallpaper set."
        r = subprocess.run(["plasma-apply-wallpaperimage", path], capture_output=True)
        if r.returncode == 0:
            return True, "Desktop wallpaper set."
        return False, "Couldn't set the wallpaper on this desktop; the image is saved so you can set it yourself."
    except Exception as e:
        return False, f"Couldn't set the wallpaper: {e}"


def lan_ip():
    """This computer's address on the local network (no traffic is sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


PAGE = """<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vector Studio wallpaper</title><style>body{{margin:0;background:#111;color:#eee;font:16px system-ui;text-align:center}}
img{{max-width:100%;max-height:78vh;margin:12px auto;display:block;border-radius:12px}}a{{display:inline-block;margin:8px;padding:12px 22px;
background:#4F6BED;color:#fff;border-radius:10px;text-decoration:none}}p{{color:#aaa;font-size:14px;padding:0 16px}}</style></head>
<body><img src="/{name}" alt="wallpaper"><a href="/{name}" download="{name}">Download</a>
<p>iPhone: press and hold the picture, then Save to Photos (or Add to Photos). Android: tap Download.
Then set it as your wallpaper from Photos or Settings.</p></body></html>"""


class PhoneShare:
    """Serve one image to phones on the same network until stop() is called."""

    def __init__(self, path):
        from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
        self.path = os.path.abspath(path)
        name = os.path.basename(self.path)
        data_path = self.path

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path in ("/", "/index.html"):
                    body = PAGE.format(name=name).encode()
                    ctype = "text/html; charset=utf-8"
                elif self.path.lstrip("/") == name:
                    with open(data_path, "rb") as f:
                        body = f.read()
                    ctype = "image/png" if name.lower().endswith(".png") else "image/jpeg"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        self.server = ThreadingHTTPServer(("0.0.0.0", 0), H)
        self.url = f"http://{lan_ip()}:{self.server.server_address[1]}/"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        try:
            self.server.shutdown()
            self.server.server_close()
        except Exception:
            pass


def qr_image(text, box=8):
    """A QR code of text as a PIL image, or None when the qrcode package isn't installed."""
    try:
        import qrcode
    except ImportError:
        return None
    q = qrcode.QRCode(border=2, box_size=box)
    q.add_data(text)
    q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").convert("RGB")
