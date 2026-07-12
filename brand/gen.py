#!/usr/bin/env python3
"""Regenerate the Ledvar raster assets in place, from the mark geometry — stdlib only.
Run from anywhere: `python3 brand/gen.py`. Writes into this file's own directory, so the
protocol repo's brand/ is the single source of truth. Deterministic: re-running produces
byte-identical files (a clean `git status` means nothing drifted).

The SVGs are hand-authored (not generated). The social banners are SVG too; render their PNGs with
  rsvg-convert -w 1280 -h 640 social/banner-dark.svg -o social/banner-dark.png
(and likewise `light`) — kept out of here because font rasterization isn't byte-deterministic.

Accent color is the single constant ACC below — change it to recolor every raster at once."""
import os, struct, zlib

B = os.path.dirname(os.path.abspath(__file__))
INK = (0x2A, 0x2F, 0x3A)       # slate
ACC = (0xE0, 0xA4, 0x3B)       # amber — the "changed" bar
PAPER = (0xFB, 0xFB, 0xF8)
LIGHTBAR = (0xF4, 0xF4, 0xEF)
RX = 1.8
BARS = [(5, 6.0, 18, 3.6, False), (9, 12.5, 18, 3.6, True),
        (5, 19.0, 18, 3.6, False), (5, 25.5, 18, 3.6, False)]
SS = 4


def _inside(px, py, x0, y0, x1, y1, r):
    dx = max(x0 + r - px, 0.0, px - (x1 - r))
    dy = max(y0 + r - py, 0.0, py - (y1 - r))
    return dx * dx + dy * dy <= r * r


def render(n, scale=1.0, bg=None, inkbar=INK):
    ps = n * scale / 32.0
    bars = [(x, y, x + w, y + h, acc) for (x, y, w, h, acc) in BARS]
    out = bytearray(n * n * 4)
    for j in range(n):
        for i in range(n):
            ci = ca = 0
            for sy in range(SS):
                vy = 16 + ((j + (sy + 0.5) / SS) - n / 2) / ps
                for sx in range(SS):
                    vx = 16 + ((i + (sx + 0.5) / SS) - n / 2) / ps
                    for (x0, y0, x1, y1, acc) in bars:
                        if y0 - RX <= vy <= y1 + RX and _inside(vx, vy, x0, y0, x1, y1, RX):
                            ca += acc; ci += (not acc); break
            cov = ci + ca
            a = cov / (SS * SS)
            fg = ACC if ca >= ci else inkbar
            o = (j * n + i) * 4
            if bg is None:
                out[o], out[o+1], out[o+2], out[o+3] = fg[0], fg[1], fg[2], round(255 * a)
            else:
                out[o] = round(fg[0]*a + bg[0]*(1-a))
                out[o+1] = round(fg[1]*a + bg[1]*(1-a))
                out[o+2] = round(fg[2]*a + bg[2]*(1-a))
                out[o+3] = 255
    return bytes(out)


def _png(n, rgba):
    def ck(t, d):
        c = t + d
        return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for j in range(n):
        raw.append(0); raw += rgba[j*n*4:(j+1)*n*4]
    return (b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
            + ck(b"IDAT", zlib.compress(bytes(raw), 9)) + ck(b"IEND", b""))


def _dib(n, rgba):
    """A BMP/DIB icon entry: BITMAPINFOHEADER + 32-bit BGRA (bottom-up) + a 1bpp AND mask (all zero;
    the alpha channel carries transparency). This is what the Windows resource compiler / Explorer
    expect for the small sizes — an all-PNG .ico can render blank there."""
    hdr = struct.pack("<IiiHHIIiiII", 40, n, 2 * n, 1, 32, 0, 0, 0, 0, 0, 0)
    xor = bytearray()
    for j in range(n - 1, -1, -1):  # rows bottom-up
        row = j * n * 4
        for i in range(n):
            o = row + i * 4
            xor += bytes((rgba[o + 2], rgba[o + 1], rgba[o], rgba[o + 3]))  # B,G,R,A
    andmask = bytes(((n + 31) // 32) * 4 * n)  # padded rows, all zero
    return hdr + bytes(xor) + andmask


def _ico(path, entries):
    """entries: {size: blob} — blob may be PNG or DIB bytes; the .ico directory is the same."""
    sizes = sorted(entries)
    ents, blob, off = [], b"", 6 + 16 * len(sizes)
    for n in sizes:
        d = entries[n]
        ents.append(struct.pack("<BBBBHHII", n & 0xFF, n & 0xFF, 0, 0, 1, 32, len(d), off))
        blob += d; off += len(d)
    open(path, "wb").write(struct.pack("<HHH", 0, 1, len(sizes)) + b"".join(ents) + blob)


def _app_ico(path, scale, bg, inkbar):
    """Windows-robust app icon: DIB for the small sizes, PNG for 256."""
    ent = {n: _dib(n, render(n, scale, bg, inkbar)) for n in (16, 32, 48, 64, 128)}
    ent[256] = _png(256, render(256, scale, bg, inkbar))
    _ico(path, ent)


def main():
    for d in ("png", "favicon", "app-icon", "avatar"):
        os.makedirs(f"{B}/{d}", exist_ok=True)
    for n in (16, 32, 64, 128, 256, 512):
        open(f"{B}/png/ledvar-{n}.png", "wb").write(_png(n, render(n)))
    ico_sizes = (16, 32, 48, 64, 128, 256)
    _ico(f"{B}/favicon/favicon.ico", {n: _png(n, render(n)) for n in ico_sizes})
    _app_ico(f"{B}/app-icon/ledvar-app-dark.ico", 0.68, INK, LIGHTBAR)
    _app_ico(f"{B}/app-icon/ledvar-app-light.ico", 0.68, PAPER, INK)
    _app_ico(f"{B}/app-icon/ledvar-app-transparent.ico", 0.68, None, INK)
    open(f"{B}/app-icon/ledvar-app-256.png", "wb").write(_png(256, render(256, 0.68, INK, LIGHTBAR)))
    open(f"{B}/avatar/avatar-dark.png", "wb").write(_png(512, render(512, 0.62, INK, LIGHTBAR)))
    open(f"{B}/avatar/avatar-light.png", "wb").write(_png(512, render(512, 0.62, PAPER, INK)))
    print("regenerated rasters in", B)


if __name__ == "__main__":
    main()
