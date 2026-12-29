"""PS1 TIM pictures: find every one in a file, decode to RGB, save PNGs.

    python -X utf8 tools/tim.py FILE [--out DIR] [--clut N]    list the file's TIMs; with --out, write PNGs
"""
import struct
import sys
from pathlib import Path

import numpy as np

PX_PER_WORD = {0: 4, 1: 2, 2: 1}


def parse(data, pos=0):
    """dict for the 4/8/16-bit TIM at pos, or None. clut and pix are (x, y, w, h, u16 array of rows)."""
    if pos + 20 > len(data):
        return None
    magic, flags = struct.unpack_from("<II", data, pos)
    mode, end = flags & 7, pos + 8
    if magic != 0x10 or flags & ~0xF or mode > 2:
        return None
    blocks = []
    for _ in range(1 + (flags >> 3)):
        if end + 12 > len(data):
            return None
        size, x, y, w, h = struct.unpack_from("<IHHHH", data, end)
        # GP*.D give y = 316 for a 480-line picture, so only the size is a usable check, not the VRAM bounds
        if not w or not h or w > 1024 or h > 512 or not w * h * 2 + 12 <= size <= w * h * 2 + 15 \
                or end + size > len(data):
            return None
        blocks.append((x, y, w, h, np.frombuffer(data, "<u2", w * h, end + 12).reshape(h, w)))
        end += size
    return {"pos": pos, "end": end, "mode": mode, "clut": blocks[0] if flags & 8 else None, "pix": blocks[-1]}


def find(data):
    out, pos = [], 0
    while (pos := data.find(b"\x10\0\0\0", pos)) >= 0:
        t = parse(data, pos) if pos % 4 == 0 else None
        if t:
            out.append(t)
        pos = t["end"] if t else pos + 1
    return out


def indices(t):
    """Palette index per pixel (4/8-bit), or the raw 16-bit colours."""
    *_, pix = t["pix"]
    if t["mode"] == 0:
        return np.stack([(pix >> s) & 15 for s in (0, 4, 8, 12)], -1).reshape(len(pix), -1)
    if t["mode"] == 1:
        return np.stack([pix & 255, pix >> 8], -1).reshape(len(pix), -1)
    return pix


def rgb(t, clut=0):
    idx = indices(t)
    if t["mode"] < 2:
        n = 16 if t["mode"] == 0 else 256
        pal = t["clut"][4].reshape(-1)[clut * n:(clut + 1) * n] if t["clut"] else np.arange(n, dtype=np.uint16) * (0x7FFF // n)
        pal = np.pad(pal, (0, n - len(pal)))
        idx = pal[idx]
    return np.stack([((idx >> s) & 31).astype(np.uint8) << 3 for s in (0, 5, 10)], -1)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    opt = lambda name, default: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    out = opt("--out", None)
    for i, t in enumerate(find(src.read_bytes())):
        x, y, w, h, _ = t["pix"]
        c = t["clut"]
        print(f"{i} @{t['pos']:#x}-{t['end']:#x} {(4, 8, 16)[t['mode']]}bpp {w * PX_PER_WORD[t['mode']]}x{h} vram {x},{y}"
              + (f" clut {c[0]},{c[1]} {c[2]}x{c[3]}" if c else " no clut"))
        if out:
            from PIL import Image
            Path(out).mkdir(parents=True, exist_ok=True)
            Image.fromarray(rgb(t, int(opt("--clut", 0)))).save(Path(out) / f"{src.stem}_{i:02d}.png")
