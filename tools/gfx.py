"""English versions of the picture text listed in script/gfx.tsv and script/lists.tsv (docs/re/graphics.md).

    python -X utf8 tools/gfx.py [OUT]    draw everything from the original dump's assets, write before|after sheets

insert(assets) redraws the TIMs of an unpacked disc in place: same size, same palette, same VRAM slot. A row names one
TIM; every pixel-identical copy in PACKS gets the same English. Text that doesn't fit its picture raises an error.
"""
import csv
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import gfx_lists
import gfx_seals
import tim

ROOT = Path(__file__).resolve().parents[1]
FONTS = {"italic": "LiberationSerif-Italic.ttf", "bi": "LiberationSerif-BoldItalic.ttf", "serif": "LiberationSerif-Bold.ttf",
         "sans": "LiberationSans-Bold.ttf", "narrow": "LiberationSansNarrow-Bold.ttf"}
PACKS = ["0_TT00.D", "0_TT01.D", "0_ASAVE.D", "0_MCMSG.D", "0_CS00.D", "0_CL00.D", "0_CL01.D", "0_G000.D", "0_G001.D",
         "0_G002.D", "0_LDT0.D", "0_LDT1.D", "0_OP00.D", "2_TEACH.D",
         *(f"0_LD{side}{n:X}.D" for side in "01" for n in range(11))]
# Kanji names whose romaji sits in the next picture: blanked, the English is on the romaji line (docs/decisions.md D9).
BLANK = [f"G:0_LD{side}{n:X}.D#04" for side in "01" for n in range(11)] + ["G:0_LDT0.D#09", "G:0_LDT1.D#09"]


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / FONTS[name]), size, layout_engine=ImageFont.Layout.BASIC)


def ink(text, name, size, squeeze=1.0):
    """Coverage 0..1 of one line, cropped to its advance and the font's full line height."""
    k = 1 if squeeze == 1 else 4  # squeezed: draw wide, average down
    f = font(name, size * k)
    pad = size // 3 * k  # italics lean out of their advance
    asc, desc = f.getmetrics()
    im = Image.new("L", (int(f.getlength(text.replace("○", "\u2003").replace("×", "\u2003"))) + 2 * pad, asc + desc))
    pen = ImageDraw.Draw(im)
    pen.text((pad, 0), text.replace("○", "\u2003").replace("×", "\u2003"), 255, font=f)
    for n, c in enumerate(text):  # the pad's buttons, drawn as bold as the letters around them
        if c in "○×":
            f_box = pen.textbbox((0, 0), "H", font=f)
            tall = f_box[3] - f_box[1]
            x = pad + f.getlength(text[:n].replace("○", "\u2003")) + (f.getlength("\u2003") - tall) / 2
            box = [x, f_box[1], x + tall, f_box[3]]
            if c == "○":
                pen.ellipse(box, outline=255, width=max(2, size * k // 9))
            else:
                pen.line(box, 255, max(2, size * k // 7))
                pen.line([box[0], box[3], box[2], box[1]], 255, max(2, size * k // 7))
    if k > 1:
        im = im.resize((max(1, round(im.width / k * squeeze)), round(im.height / k)), Image.BOX)
    a = np.asarray(im) / 255
    cols = np.flatnonzero(a.max(0) > .1)
    return a[:, cols[0]:cols[-1] + 1] if len(cols) else a[:, :1]


def layout(shape, text, name, size, box=None, align="c", pitch=None, least=.72, valign="m"):
    """Coverage picture of shape (h, w) with the lines in box (x0, y0, x1, y1). One size and squeeze for all lines."""
    h, w = shape
    x0, y0, x1, y1 = box or (0, 0, w, h)
    lines = text.split("\\n")
    while True:
        widest = max(ink(s, name, size).shape[1] for s in lines)
        squeeze = min(1.0, (x1 - x0) / widest)
        if squeeze >= least:
            break
        size -= 1
        if size < 9:
            raise ValueError(f"{text!r} doesn't fit {x1 - x0} px")
    out = np.zeros(shape)
    rows = [ink(s, name, size, squeeze) for s in lines]
    while max(r.shape[1] for r in rows) > x1 - x0:  # squeezed ink comes out a pixel or three wider than asked
        squeeze *= .98
        rows = [ink(s, name, size, squeeze) for s in lines]
    pitch = pitch or round(size * 1.05)
    full = np.vstack([r.max(1, keepdims=True) for r in rows[:1]])
    top, bottom = np.flatnonzero(full[:, 0] > .1)[[0, -1]]
    # centre on capital height, so descenders don't push a line up
    cap = np.flatnonzero(ink("H", name, size).max(1) > .3)
    block = cap[-1] - cap[0] + 1 + pitch * (len(lines) - 1)
    y = {"m": y0 + (y1 - y0 - block) // 2, "t": y0, "b": y1 - block}[valign] - cap[0]
    for n, r in enumerate(rows):
        r = r[:, :x1 - x0]
        x = {"l": x0, "c": x0 + (x1 - x0 - r.shape[1]) // 2, "r": x1 - r.shape[1]}[align]
        for sy in range(len(r)):
            ty = y + n * pitch + sy
            if 0 <= ty < h:
                out[ty, x:x + r.shape[1]] = np.maximum(out[ty, x:x + r.shape[1]], r[sy])
            elif r[sy].max() > .3:
                raise ValueError(f"{text!r} leaves the picture at row {ty}")
    return out


def blur(a, radius):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im) / 255


def shift(a, dx, dy):
    out = np.zeros_like(a)
    out[dy:, dx:] = a[:a.shape[0] - dy, :a.shape[1] - dx]
    return out


def grow(a, r=1):
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) / 255


def through(colours, level):
    """Level 0..1 through a palette's colours, darkest to brightest."""
    rgb = np.stack([((colours >> s) & 31) * 8.226 for s in (0, 5, 10)], -1)
    rgb = rgb[rgb.sum(1).argsort()]
    at = np.clip(level, 0, 1) * (len(rgb) - 1)
    return np.stack([np.interp(at, np.arange(len(rgb)), rgb[:, c]) for c in range(3)], -1)


def ramp(shape, top, bottom, y0=0, y1=None):
    y = np.clip((np.arange(shape[0]) - y0) / max(1, (y1 or shape[0]) - y0), 0, 1)
    return (top + (bottom - top) * y)[:, None] * np.ones(shape)


def over(base, cover, value):
    return base * (1 - cover) + value * cover


# ---- styles: (coverage of the English) -> grey or RGB picture, 0..255, on the original's black ----

def named(shape, text, size=22, left=False):
    """Character and faction names: italic with a light-to-grey ramp and a dark drop shadow."""
    h, w = shape
    m = layout(shape, text, "bi", size, (3, 0, w - 5, h - 3), "l" if left else "c", least=.90)
    return over(np.maximum(grow(m) * 45, shift(m, 2, 2) * 85), m, ramp(shape, 250, 150, 6, h - 6))


def outlined(shape, text, name, size, box=None, align="c", rim=90, **kw):
    m = layout(shape, text, name, size, box, align, **kw)
    return over(grow(m) * rim, m, 255)


def message(shape, text):
    """Memory card prompts: white serif in a soft glow, 24 px per line."""
    h, w = shape
    n = text.count("\\n") + 1
    m = layout(shape, text, "serif", 20, (5, 0, w - 5, h), "c", pitch=min(24, h // n))
    return np.maximum(blur(grow(m), 2) * 95, m * 250)


def draw(key, orig, text, pal):
    """English picture for one row: (H, W) grey or (H, W, 3) colour, 0..255, from the original picture and its CLUT."""
    h, w = shape = orig.shape[:2]
    pack, n = key[2:].split("#")
    n = int(n)
    if pack in ("0_ASAVE.D", "0_MCMSG.D"):
        return message(shape, text)
    if pack == "0_TT00.D":
        if n == 0:
            m = layout(shape, text, "narrow", 15, (2, 2, w - 2, 48), pitch=16)
            return over(np.full(shape, 24.), m, 255)
        head, body = text.split("\\n", 1)
        m = np.maximum(layout(shape, head, "serif", 18, (8, 5, w - 8, 22)),
                       layout(shape, body, "serif", 30, (6, 25, w - 6, 82), pitch=30))
        if n == 3:  # the white glow behind the red letters
            return through(pal, blur(grow(m, 2), 2) * 1.5)
        edge = np.clip(grow(m) - m, 0, 1)[..., None]
        return m[..., None] * np.array([165, 2, 8]) + edge * np.array([205, 105, 105])
    if pack == "0_TT01.D":
        if n < 7:
            return outlined(shape, text, "serif", 21, (2, 0, w - 2, h - 3), least=.62)
        if n < 17:  # blurred shadow of the same word
            m = layout(shape, text, "serif", 21, (8, 6, w - 8, h - 9), least=.62)
            return blur(grow(m), 2) * 150
        if n < 27:
            return named(shape, text)
        return over(np.zeros(shape), layout(shape, text, "narrow", 16, (1, 3, w - 1, h - 3), "l", pitch=23, valign="t"), 255)
    if pack == "0_CS00.D":
        if n in (2, 3):
            m = layout(shape, text, "bi", 24, (4, 2, w - 8, h - 6), pitch=25, least=.90)
            return over(shift(m, 4, 4) * 60, m, 255)
        if n in (13, 54, 60, 61):
            m = layout(shape, text, "narrow", 15, (2, 2, w - 2, h - 2), pitch=18)
            return m * 255 if n != 61 else m[..., None] * np.array([250, 150, 150]) + (grow(m) - m)[..., None] * np.array([165, 30, 30])
        if n < 33:
            return named(shape, text)
        if n < 60:
            two = "\\n" in text
            m = layout(shape, text, "bi", 12 if two else 17, (2, 1, w - 2, h), pitch=11, valign="t" if two else "m")
            return m * ramp(shape, 255, 205)
        if n == 68:
            return handicap(orig, text)
        return layout(shape, text, "bi", 16, (1, 0, w - 1, h)) * 255
    if pack.startswith("0_G0"):
        if n < 15:
            return named(shape, text)
        m = layout(shape, text, "italic", 27, (3, 0, w - 7, h - 4))
        return over(shift(m, 3, 3) * 45, m, 255)
    if pack == "0_OP00.D":
        return layout(shape, text, "italic", 43, (3, 0, w - 3, h - 2)) * 255
    if pack.startswith("0_LD"):
        if n in (3, 4):  # only the kanji go: "Introduction" below them stays
            m = np.zeros(shape)
            if n == 3:
                m = layout(shape, text, "italic", 58, (18, 14, 150, 74), "l")
            else:
                m = blur(layout(shape, text, "italic", 58, (26, 20, 158, 80), "l"), 1)
            out = m * (ramp(shape, 255, 130, 18, 72) if n == 3 else 36)
            keep = 77 if n == 3 else 83
            out[keep:] = orig[keep:, :, 0]
            return out
        # The disc's own lettering, respelled: columns copied from the original, a gap of None between them.
        cut = {"0_LD00.D": [(0, 79)], "0_LD09.D": [(63, 99), None, (2, 62)], "0_LDT0.D": [(0, 75), (81, 112)]}[pack]
        strip = np.hstack([np.zeros((h, 2, 3)) if c is None else orig[:, slice(*c)] for c in cut])
        if pack == "0_LD09.D":
            strip = np.hstack([np.zeros((h, 2, 3)), strip])
        return np.hstack([strip, np.zeros((h, w - strip.shape[1], 3))])
    if pack == "2_TEACH.D":
        if h == 16 and w == 76:
            return button(orig, text)
        if h == 12:  # topic titles: the game centres the whole picture, in the list and on the lesson banner
            return layout(shape, text, "serif", 12, (0, 0, w, h - 2), least=.68) * 215
        if n == 43:
            return layout(shape, text, "serif", 14, (0, 0, w, h)) * 215
        return layout(shape, text, "bi", 13, (0, 0, w, h), pitch=11, least=.7) * 215
    raise ValueError(f"no style for {key}")


# Tutorial button plates, all one pill 73 px wide: per row, the columns where dark rim, middle tone and fill begin.
# 37 = none in that row.
PILL = [(5, 37, 37), (3, 6, 37), (2, 3, 5), (1, 2, 3), (1, 2, 3), *[(1, 1, 2)] * 5, (1, 2, 3), (1, 2, 3), (2, 3, 5),
        (3, 6, 37), (5, 37, 37)]


def button(orig, text):
    """Tutorial button plates: the bare pill in the plate's own three colours, then white letters with a dark rim."""
    out = orig.astype(float)

    def common(part):
        part = part.reshape(-1, 3)
        colours, seen = np.unique(part[part.min(1) < 190], axis=0, return_counts=True)  # not the white letters
        return colours[seen.argmax()]

    tones = [common(orig[0, 8:64]), common(orig[1, 8:64]), common(orig[3:12, 3:70])]
    out[out.max(2) > tones[0].max() + 20] = 0
    for y, starts in enumerate(PILL):
        for x, tone in zip(starts, tones):
            out[y, x:73 - x] = tone
    m = layout(out.shape[:2], text, "narrow", 12, (7, 0, 69, 16), least=.62)[..., None]
    rim = grow(m[..., 0])[..., None]
    return over(over(out, rim, out * .45), m, 250)


def handicap(orig, text):
    """The disc's own typo (HANDYCAP), on a bar that fades from left to right: rebuild the bar, then the word."""
    out = orig.astype(float)
    clean = out[:, 122:123] * np.ones((1, 121, 1))
    out[:, :121] = clean
    m = layout(out.shape[:2], text, "bi", 20, (3, 0, 116, out.shape[0]), "l")
    return over(over(out, shift(m, 1, 1)[..., None], 40), m[..., None], 245)


# ---- palette ----

def store(t, new, changed=None):
    """Write an RGB or grey picture into the TIM's own palette. Transparent stays transparent."""
    *_, packed = t["pix"]
    old = tim.indices(t)
    pal = t["clut"][4].reshape(-1)
    n = 16 if t["mode"] == 0 else 256
    pal = pal[:n]
    rgb = np.stack([((pal >> s) & 31) * 8.226 for s in (0, 5, 10)], -1)
    if new.ndim == 2:
        new = np.repeat(new[..., None], 3, 2)
    used = np.unique(old)
    want, where = np.unique(np.clip(new, 0, 255).round().astype(np.int32) @ [65536, 256, 1], return_inverse=True)
    want = np.stack([want >> 16, want >> 8 & 255, want & 255], -1)  # packed: unique on rows took a third of the run
    near = used[((want[:, None].astype(float) - rgb[used][None]) ** 2).sum(-1).argmin(1)]
    idx = near[where.reshape(-1)].reshape(old.shape)
    if changed is not None:
        idx = np.where(changed, idx, old)
    per = 4 if n == 16 else 2
    packed[:] = sum(idx[:, k::per].astype(np.uint16) << (16 // per * k) for k in range(per))


def rows():
    out = {}
    for name in ("gfx", "lists"):
        with open(ROOT / "script" / f"{name}.tsv", encoding="utf8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if not r["en"]:
                    raise ValueError(f"{r['id']}: no English")
                out[r["id"]] = r["en"]
    return out


def load(path):
    data = bytearray(path.read_bytes())
    return data, tim.find(data)


def insert(assets):
    """Redraw every picture. Returns the ids drawn, copies included."""
    english = rows()
    paths = {p.name[5:]: p for p in assets.iterdir()}
    packs = {name: load(paths[name]) for name in PACKS}

    def same(t):
        return tim.indices(t).tobytes() + t["clut"][4].tobytes()

    source, done = {}, set()
    for key in [k for k in english if k.startswith("G:")] + BLANK:
        pack, n = key[2:].split("#")
        if not gfx_seals.owns(pack, int(n)):
            source[same(packs[pack][1][int(n)])] = key
    # Palettes differ slightly between some copies, so compare the pixels alone when the full match fails.
    by_pixels = {k[:-32]: v for k, v in source.items()}
    for name, (data, tims) in packs.items():
        for n, t in enumerate(tims):
            if t["mode"] != 0 or gfx_seals.owns(name, n):
                continue
            key = source.get(same(t)) or by_pixels.get(tim.indices(t).tobytes())
            if key is None:
                continue
            orig = tim.rgb(t)
            store(t, draw(key, orig, english[key], t["clut"][4][0]) if key not in BLANK else np.zeros(orig.shape[:2]))
            done.add(f"G:{name}#{n:02d}")
    done |= gfx_seals.insert(packs, english, store, paths["1_PFS.B"])
    for name, (data, _) in packs.items():
        paths[name].write_bytes(data)
    done |= gfx_lists.insert(paths, english, store)
    if missing := {k for k in english if k[0] in "GL"} - done:
        raise ValueError(f"not drawn: {sorted(missing)}")
    compare(done)
    return done


def inventory():
    """Every id docs/re/graphics_ids.txt lists, so a row deleted from script/ can't go unnoticed."""
    out = set()
    for line in (ROOT / "docs/re/graphics_ids.txt").read_text(encoding="utf8").splitlines():
        if line and not line.startswith("#"):
            head, *ids = line.split()
            out |= {f"{head}:{i}" if head.startswith("L:") else f"G:{head}#{i}" for i in ids}
    return out


def compare(done):
    if lost := inventory() - done:
        raise ValueError(f"in the survey but not drawn: {sorted(lost)}")
    if new := done - inventory():
        raise ValueError(f"add to docs/re/graphics_ids.txt: {sorted(new)}")


def preview(out):
    """Unpack the original dump, redraw, and write one before|after sheet per pack plus the full-size lists."""
    import shutil
    src = ROOT / "work/disc-identity/assets"
    work = out / "assets"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    names = [*PACKS, *(f"0_GP{c:X}00.D" for c in range(11))]
    files = [p for p in src.iterdir() if p.name[5:] in names]
    for p in [*files, *src.glob("????_1_PFS.B")]:
        shutil.copy(p, work)
    done = insert(work)
    for p in files:
        name = p.name[5:]
        a, b = load(p)[1], load(work / p.name)[1]
        ids = [n for n in range(len(a)) if f"G:{name}#{n:02d}" in done]
        if name.startswith("0_GP"):
            Image.fromarray(tim.rgb(b[0])).save(out / f"{name[:-2]}.png")
            continue
        sheet = Image.new("RGB", (1100, 6000), (70, 0, 70))
        x = y = tall = 0
        for n in ids:
            was, now = tim.rgb(a[n]), tim.rgb(b[n])
            pair = np.full((max(len(was), len(now)), was.shape[1] + 3 + now.shape[1], 3), 120, np.uint8)
            pair[:len(was), :was.shape[1]] = was  # a widened sprite is bigger than the original
            pair[:len(now), was.shape[1] + 3:] = now
            im = Image.fromarray(pair)
            if im.width < 540:
                im = im.resize((im.width * 2, im.height * 2), 0)
            if x + im.width > sheet.width:
                x, y, tall = 0, y + tall + 4, 0
            sheet.paste(im, (x, y))
            x, tall = x + im.width + 8, max(tall, im.height)
        sheet.crop((0, 0, sheet.width, y + tall)).save(out / f"{name[:-2]}.png")
    fields = sum(k.startswith("L:") for k in done)
    print(f"{len(done) - fields} labels and 11 command lists ({fields} text fields) redrawn in {out}")


if __name__ == "__main__":
    preview(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work/gfx")
