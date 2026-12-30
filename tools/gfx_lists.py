"""Gallery command lists (0_GPx00.D, 11 full-screen 8bpp pictures): erase the Japanese, draw script/lists.tsv.

An id is L:<list>:<row>:<box>. Rows count the table's 12 lines from the top; box is the move-name plate ("name", or
"gold" for the sword moves) or an x range the English may use, chosen to stop short of the button icons.
"""
import numpy as np

import tim

NAMES = [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]  # list -> G:0_CS00.D#.. row holding the fighter's name
HEAVEN = {0, 1, 2, 3, 4, 10}
TITLE = {True: (312, 40, 614, 134), False: (18, 42, 376, 134)}
MOTIF = {True: (26, 22, 114, 160), False: (518, 22, 616, 131)}
COVERED = {2, 3, 6, 8, 10}  # these fighters stand in front of the emblem: the English goes level, on bare backdrop
LEVEL = {True: (340, 47, 466, 71), False: (176, 47, 300, 71)}
LABEL = (20, 138, 113, 164)
PLATE = (62, 209)


def lines(img):
    """The 12 table rows as (top, bottom), from the black rules between them."""
    dark = (img[165:462, 215:600].max(2) < 110).mean(1) > .8
    rules = [165 + i for i in np.flatnonzero(dark)]
    rules = [y for y in rules if y - 1 not in rules]
    if len(rules) != 13:
        raise ValueError(f"expected 13 rules, found {rules}")
    return [(a + 1, b) for a, b in zip(rules, rules[1:])]


def erase(img, box, mask, spread=2, soften=60):
    """Replace the masked pixels of a box by a blend of the clean pixels either side in the row, then even it out with
    the rows above and below (soften=0 keeps the backdrop's scan lines)."""
    from gfx import grow
    x0, y0, x1, y1 = box
    part = img[y0:y1, x0:x1]
    mask = grow(mask.astype(float), spread) > 0
    xs = np.arange(x1 - x0)
    if mask.all():
        raise ValueError(f"nothing clean in {box}")
    solid = mask.all(1)
    for row, bad in zip(part, mask):
        if bad.any() and not bad.all():
            for c in range(3):
                row[bad, c] = np.interp(xs[bad], xs[~bad], row[~bad, c])
    ys = np.arange(y1 - y0)
    for x in xs if solid.any() else ():
        for c in range(3):
            part[solid, x, c] = np.interp(ys[solid], ys[~solid], part[~solid, x, c])
    for _ in range(soften):
        p = np.pad(part, ((1, 1), (1, 1), (0, 0)), "edge")
        part[mask] = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)[mask]


def write(img, box, text, colour, name="narrow", size=14, align="c", rim=None, **kw):
    from gfx import grow, layout
    x0, y0, x1, y1 = box
    m = layout((y1 - y0, x1 - x0), text, name, size, (0, 0, x1 - x0, y1 - y0), align, **kw)
    part = img[y0:y1, x0:x1]
    if rim is not None:
        edge = grow(m)[..., None]
        part[:] = part * (1 - edge) + np.array(rim) * edge
    part[:] = part * (1 - m[..., None]) + np.array(colour) * m[..., None]


def motifs(images, english):
    """The faded faction name behind the fighter. It is the same pixels in every list of a faction, so where two lists
    agree on something lighter than the bare scan lines (read off the picture's edge), that is the kanji. Then the
    English goes on whatever is bare, never over the fighter."""
    from gfx import layout
    for heaven in (True, False):
        members = [c for c in images if (c in HEAVEN) == heaven]
        x0, y0, x1, y1 = MOTIF[heaven]
        edge = slice(4, 24) if heaven else slice(618, 636)
        base = np.median([images[c][y0:y1, edge] for c in members], axis=(0, 2))[:, None].repeat(x1 - x0, 1)
        gold = np.median(base.max(2), axis=1) > 80  # the bar has a grain: copy a bare stretch of it
        away = slice(x0 + 200, x1 + 200) if heaven else slice(x0 - 190, x1 - 190)
        base[gold] = np.median([images[c][y0:y1, away] for c in members], axis=0)[gold]
        parts = np.stack([images[c][y0:y1, x0:x1] for c in members])
        votes = np.stack([(np.abs(parts - p).max(3) < 24).sum(0) for p in parts])
        shared = np.take_along_axis(parts, votes.argmax(0)[None, ..., None], 0)[0]  # the emblem with no fighter on it
        kanji = (votes.max(0) >= 2) & ((shared - base).max(2) > -8)
        word = english["H:heaven" if heaven else "H:earth"].upper()
        clear = min(y1, LABEL[1] - 2) - y0 if heaven else y1 - y0  # stop above the "Psychic Techniques" label
        m = np.rot90(layout((x1 - x0, y1 - y0), word, "italic", 34, (2, 0, clear, x1 - x0)), -1)[..., None]
        for c, part in zip(members, parts):
            gone = kanji & (np.abs(part - shared).max(2) < 30)
            if heaven:  # the label is shared too, but heading() takes it off with what lies behind it
                gone[LABEL[1] - y0:, :LABEL[2] - x0] &= ~label_mask(images[c])[:y1 - LABEL[1], x0 - LABEL[0]:]
            near = np.pad(gone, 1).astype(int)
            near = sum(np.roll(near, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1))[1:-1, 1:-1]
            gone = near >= 5  # majority of the 3x3 around it: no specks either way
            part = np.where(gone[..., None], base, part)
            bare = (np.abs(part - base).max(2) < 14)[..., None]
            images[c][y0:y1, x0:x1] = np.where(bare, part + 58 * m, part) if c not in COVERED else part


def label_mask(img):
    """The pixels of the old "psychic techniques" label inside LABEL."""
    from gfx import grow
    x0, y0, x1, y1 = LABEL
    part = img[y0:y1, x0:x1]
    red =(part[..., 0] > 140) & (part[..., 1] < 75)
    if (part[red, 0] > 190).sum() > 300:
        return grow(red.astype(float)) > 0  # its pale edge too, but not the white sleeve behind it
    light = part.min(2) > 118
    light[:, 112 - x0:] = False  # right of the last letter
    return grow((red | light).astype(float)) > 0


def heading(img, heaven, name, techniques):
    def old(x0, y0, x1, y1):
        part = img[y0:y1, x0:x1]
        r, g, b = part[..., 0], part[..., 1], part[..., 2]
        if heaven:
            return (part.min(2) > 112) | ((r > 150) & (g > 75) & (b < 110)) | ((r > 165) & (g < 60))
        return (part.min(2) > 105) | ((b > 88) & (b > r + 34) & (g > 28))

    x0, y0, x1, y1 = box = TITLE[heaven]
    text = old(*box)
    tail = x0 + np.flatnonzero(text[-1])  # a "g" hangs below the box, onto the panel's edge in some lists
    if 0 < len(tail) < 40:
        under = tail[0] - 6, y1, tail[-1] + 7, y1 + 4
        erase(img, under, old(*under), 1, soften=0)
    erase(img, box, text, 4, soften=0)
    write(img, (x0, y0 + 14, x1, y1 - 14), name, (214, 214, 214), "serif", 46, "r" if heaven else "l",
          rim=(150, 0, 0) if heaven else (0, 40, 130))
    x0, y0, x1, y1 = LABEL
    erase(img, (x0, y0, x1 + 8, y1), np.pad(label_mask(img), ((0, 0), (0, 8))), 1)
    write(img, (22, 136, 122, 165), techniques, (235, 235, 235), "serif", 15, "l", pitch=13,
          rim=(150, 0, 0) if heaven else (0, 20, 90))


def insert(paths, english, store):
    from gfx import layout
    images, files = {}, {}
    for c in range(11):
        path = paths[f"0_GP{c:X}00.D"]
        data = bytearray(path.read_bytes())
        t = tim.find(data)[0]
        files[c] = path, data, t
        images[c] = tim.rgb(t).astype(float) * 8.226 / 8
    before = {c: im.copy() for c, im in images.items()}
    motifs(images, english)
    done = set()
    for c, img in images.items():
        rows = lines(before[c])
        heading(img, c in HEAVEN, english[f"G:0_CS00.D#{NAMES[c]}"], english["H:techniques"])
        if c in COVERED:
            x0, y0, x1, y1 = LEVEL[c in HEAVEN]
            word = english["H:heaven" if c in HEAVEN else "H:earth"].upper()
            img[y0:y1, x0:x1] += 58 * layout((y1 - y0, x1 - x0), word, "italic", 30)[..., None]
        top = rows[0][0]
        for key, box in (("H:command", (272, top - 22, 400, top - 1)), ("H:gauge", (460, top - 22, 590, top - 1))):
            x0, y0, x1, y1 = box
            erase(img, box, img[y0:y1, x0:x1].max(2) < 135)
            write(img, box, english[key], (15, 15, 15), "sans", 15)
        for key in [k for k in english if k.startswith(f"L:{c:X}:")]:
            _, _, row, place = key.split(":")
            text = english[key]
            y0, y1 = rows[int(row)]
            y0, y1 = y0 + 1, y1 - 1
            plate = place in ("name", "gold")
            x0, x1 = PLATE if plate else map(int, place.split("-"))
            part = img[y0:y1, x0:x1]
            if plate and text != "Follow-up":
                erase(img, (x0 + 1, y0 + 1, x1 - 2, y1 - 1), part[1:-1, 1:-2].min(2) > (118 if place == "name" else 185))
                write(img, (x0 + 2, y0, x1 - 2, y1), text, (240, 240, 240), size=15,
                      rim=(70, 45, 0) if place == "gold" else (60, 0, 0) if c in HEAVEN else (0, 0, 60))
            else:
                erase(img, (x0, y0, x1, y1), part.max(2) < 150)
                for y in (y0 - 1, y1):  # strokes that ran into the soft edge of a rule
                    light = img[y, x0:x1].max(1)
                    erase(img, (x0, y, x1, y + 1), (light < np.percentile(light, 85) - 25)[None], spread=0, soften=0)
                x1 = min(x1, 604)  # clear of the panel's edge
                two = "\\n" in text
                align = "c" if plate or two or text in ("or", "360°") else "r" if text.endswith("+") else "l"
                write(img, (x0, y0, x1, y1), text, (15, 15, 15), size=11 if two else 14, align=align, pitch=10, least=.66,
                      valign="t" if two else "m")
            done.add(key)
        path, data, t = files[c]
        store(t, img, np.abs(img - before[c]).max(2) > 0)
        path.write_bytes(data)
    return done
