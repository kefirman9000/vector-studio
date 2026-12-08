"""World land mask, 720 x 360 (half-degree cells, equirectangular, row 0 = 90N).
Rasterized from Natural Earth 1:110m countries (public domain, naturalearthdata.com)."""
import base64
import zlib

W, H = 720, 360
_DATA = (
    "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"
)
_bits = None


def land(lon, lat):
    """True if the point is on land."""
    global _bits
    if _bits is None:
        _bits = zlib.decompress(base64.b64decode("".join(_DATA)))
    x = int((lon + 180) / 360 * W) % W
    y = min(H - 1, max(0, int((90 - lat) / 180 * H)))
    byte = _bits[y * (W // 8) + x // 8]
    return bool(byte & (0x80 >> (x % 8)))
