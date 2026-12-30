"""Clear screens (0_CL00.D, 0_CL01.D): the carved plaque and the five names on the seal's ring.

Each name exists twice: carved into the stone background and as a glowing sprite the game lays over the carving. Both
are drawn here from one mask, so they line up. SPRITES holds the sprites' screen positions, measured in game.
"""
import struct

import numpy as np
from PIL import Image

import tim

# background TIM -> its place on the 640x480 screen
TILES = {10: (0, 0), 11: (256, 0), 14: (512, 0), 12: (0, 256), 13: (256, 256), 15: (512, 256)}
# sprite TIM -> (x, y, clockwise angle of the text)
SPRITES = {"0_CL00.D": [(392, 148, 0), (509, 210, 72), (459, 328, 144), (338, 335, 216), (301, 205, 288)],
           "0_CL01.D": [(393, 368, 0), (299, 271, 72), (510, 274, 288), (322, 157, 144), (465, 152, 216)]}
# Arashi's one kanji has a 36x40 sprite, too small for six letters. 48x48 still fits the file's last sector and the free
# VRAM beside it. The game keeps sprite sizes and positions in 1_PFS.B as s16[10] tables: w, h, u, v, x, y.
WIDER = ("0_CL00.D", 3, 48, 48)
TABLES = 0x510
CENTRE = (429, 271)
PLAQUE = (36, 46, 370, 81)  # the flat stone inside the frame


def owns(pack, n):
    return pack in SPRITES and (n < 5 or n in TILES)


def turned(shape, text, angle):
    """Text along the ring, as large as the sprite allows."""
    from gfx import ink  # gfx imports this module
    h, w = shape
    for size in range(24, 8, -1):
        a = ink(text, "serif", size)
        rows = np.flatnonzero(a.max(1) > .1)
        a = a[rows[0]:rows[-1] + 1]
        im = Image.fromarray((a * 255).astype(np.uint8)).rotate(-angle, Image.BICUBIC, expand=True)
        b = np.asarray(im) / 255
        ys, xs = np.flatnonzero(b.max(1) > .1), np.flatnonzero(b.max(0) > .1)
        b = b[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        if b.shape[0] <= h - 4 and b.shape[1] <= w - 4:
            out = np.zeros(shape)
            y, x = (h - b.shape[0]) // 2, (w - b.shape[1]) // 2
            out[y:y + b.shape[0], x:x + b.shape[1]] = b
            return out
    raise ValueError(f"{text!r} doesn't fit {w}x{h}")


def patch(stone, mask, source):
    """Fill mask from the first of the source(k) coordinate shifts that lands on clean stone."""
    ys, xs = np.nonzero(mask)
    left = np.ones(len(ys), bool)
    out = stone.copy()
    for k in range(200):
        if not left.any():
            return out
        sy, sx = source(k, ys, xs)
        ok = left & (sy >= 0) & (sy < 480) & (sx >= 0) & (sx < 640)
        ok[ok] = ~mask[sy[ok], sx[ok]]
        out[ys[ok], xs[ok]] = stone[sy[ok], sx[ok]]
        left &= ~ok
    raise ValueError("no clean stone to copy")


def around(k, ys, xs):
    """The ring looks the same all the way round: copy from 12, -12, 14, -14 .. degrees further on."""
    a = np.radians((12 + k // 2 * 2) * (-1) ** k)
    dy, dx = ys - CENTRE[1], xs - CENTRE[0]
    return (np.rint(CENTRE[1] + dx * np.sin(a) + dy * np.cos(a)).astype(int),
            np.rint(CENTRE[0] + dx * np.cos(a) - dy * np.sin(a)).astype(int))


def smooth(stone):
    """A blank plaque: the bare band of the (already cleaned) ring, 98 to 124 px out, unrolled."""
    x0, y0, x1, y1 = PLAQUE
    y, x = np.mgrid[0:y1 - y0, 0:x1 - x0]
    r, a = 98 + np.abs(y - 26), x / 111
    return stone[np.rint(CENTRE[1] - r * np.cos(a)).astype(int), np.rint(CENTRE[0] + r * np.sin(a)).astype(int)]


def carve(stone, m, light, dark, shadow=2):
    """Raised letters lit from the top left."""
    from gfx import grow, shift
    s = np.clip(shift(grow(m), shadow, shadow) - m, 0, 1)[..., None]
    return (stone * (1 - s) + dark * s) * (1 - m[..., None] * .92) + light * m[..., None] * .92


def glow(t, m):
    """Letters and halo through the sprite's own colours, darkest to brightest."""
    from gfx import blur, grow, through
    return through(t["clut"][4][0][np.unique(tim.indices(t))], np.maximum(blur(grow(m), 2) * .62, m))


def widen(packs, pfs):
    pack, n, w, h = WIDER
    data, tims = packs[pack]
    t = tims[n]
    x, y, old_w, old_h, pix = t["pix"]
    head = bytes(data[t["pos"]:t["end"] - pix.size * 2 - 12])
    block = struct.pack("<IHHHH", w * h // 2 + 12, x, y, w // 4, h) + bytes(w * h // 2)
    # the old pixels, in the middle: insert() reads them to find the carving underneath
    canvas = np.full((h, w), int(np.bincount(tim.indices(t).ravel()).argmax()), np.uint16)
    top, left = (h - old_h) // 2, (w - old_w * 4) // 2
    canvas[top:top + old_h, left:left + old_w * 4] = tim.indices(t)
    packed = sum(canvas[:, k::4] << (4 * k) for k in range(4)).astype("<u2")
    block = block[:12] + packed.tobytes()
    grown = bytes(data[:t["pos"]]) + head + block + bytes(data[t["end"]:])
    if any(grown[len(data):]):
        raise ValueError(f"{pack}: no room for the wider sprite")
    fresh = bytearray(grown[:len(data)])
    packs[pack] = fresh, tim.find(fresh)
    table = bytearray(pfs.read_bytes())
    sx, sy, _ = SPRITES[pack][n]
    for k, (old, new) in enumerate(((36, w), (40, h), (0, 0), (144, 144), (344, sx), (339, sy))):
        at = TABLES + k * 20 + n * 2
        if struct.unpack_from("<h", table, at)[0] != old:
            raise ValueError(f"1_PFS.B sprite table changed at {at:#x}")
        struct.pack_into("<h", table, at, new)
    pfs.write_bytes(table)


def insert(packs, english, store, pfs):
    from gfx import grow, layout
    widen(packs, pfs)
    done = set()
    for pack, sprites in SPRITES.items():
        _, tims = packs[pack]
        stone = np.zeros((480, 640, 3))
        for n, (x, y) in TILES.items():
            part = tim.rgb(tims[n])
            stone[y:y + part.shape[0], x:x + part.shape[1]] = part
        light, dark = stone.reshape(-1, 3).max(0), stone.reshape(-1, 3).min(0)
        old, new = np.zeros((480, 640), bool), np.zeros((480, 640))
        for n, (x, y, angle) in enumerate(sprites):
            was = tim.rgb(tims[n]).max(2)
            h, w = was.shape
            old[y:y + h, x:x + w] |= grow((was > 150).astype(float), 3) > 0
            m = turned((h, w), english[f"G:{pack}#{n:02d}"], angle)
            new[y:y + h, x:x + w] = np.maximum(new[y:y + h, x:x + w], m)
            store(tims[n], glow(tims[n], m))
            done.add(f"G:{pack}#{n:02d}")
        clean = patch(stone, old, around)
        x0, y0, x1, y1 = PLAQUE
        clean[y0:y1, x0:x1] = smooth(clean)
        out = carve(clean, new, light * .82, dark)
        plate = layout((480, 640), english[f"G:{pack}#10"], "serif", 22, (x0 + 8, y0, x1 - 8, y1), least=.8)
        out = carve(out, plate, light, dark)
        touched = np.abs(out - stone).max(2) > 0
        for n, (x, y) in TILES.items():
            h, w = tim.indices(tims[n]).shape
            box = slice(y, y + h), slice(x, x + w)
            if touched[box].any():
                store(tims[n], out[box], touched[box])
                done.add(f"G:{pack}#{n:02d}")
    return done
