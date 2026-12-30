"""Original five-column Latin bitmaps. Bit 0 is the top, bit 7 a descender."""
import numpy as np

import tim

ASCII = "".join(map(chr, range(32, 127)))
# Eight characters per row (last row has seven), in printable ASCII order.
GLYPHS = """
0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649552050 0004030000
001c224100 0041221c00 14083e0814 08083e0808 0080600000 0808080808 0000606000 6010080403
3e5149453e 00427f4000 6251494946 2241494936 1814127f10 2745454539 3c4a494930 0161110907
3649494936 064949291e 0000363600 0080660000 0814224100 1414141414 0041221408 0201510906
3e415d555e 7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e41495172
7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e
7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f
6314081463 0304780403 6151494543 007f414100 0304081060 0041417f00 0402010204 4040404040
0001030400 2054545478 7f48444438 3844444428 384444487f 3854545418 087e090102 18a4a4a47c
7f08040478 00447d4000 4080847d00 007f102844 00417f4000 7c04180478 7c08040478 3844444438
fc24242418 18242428fc 7c08040408 4854545424 043f444020 3c4040207c 1c2040201c 3c4030403c
4428102844 1ca0a0a07c 4464544c44 0008364100 00007f0000 0041360800 0804081008
""".split()


def glyph(ch, w):
    columns = bytes.fromhex(GLYPHS[ASCII.index(ch)])
    grid = ((np.array(list(columns)) >> np.arange(8)[:, None]) & 1).astype(bool)
    # Leave one clear column before the next letter. Double tall rows for
    # interlaced screens, including the entire descender.
    if w == 9:
        grid = grid[:, [0, 0, 1, 2, 2, 3, 4, 4]]
    elif w == 12:
        grid = grid.repeat(2, axis=1)
    grid = grid.repeat(2, axis=0)
    cell = np.zeros(({6: 16, 9: 18, 12: 24}[w], w), bool)
    y = (len(cell) - len(grid)) // 2
    cell[y:y + len(grid), :grid.shape[1]] = grid
    return cell


def paint(data, index, words, advance, page):
    """Only touch the occupied 4bpp cells and their dedicated palette."""
    t = tim.find(data)[index]
    x, y, width, height, packed = t["pix"]
    if t["mode"] != 0 or (x, y) != page or width * 4 != height:
        raise ValueError(f"unexpected font TIM {index}")
    pixels = tim.indices(t)
    ink, shade, clear = (1, 14, 15) if advance == 9 else (12, 3, 0) if advance == 6 else (12, 0, 15)
    palette = t["clut"][4][0]
    palette[ink], palette[shade], palette[clear] = 0x7fff, 0x0421, 0
    stride = 24 if advance == 12 else advance
    for i, word in enumerate(words):
        row, col = divmod(i, width * 4 // stride)
        mask = np.hstack([glyph(ch, advance) for ch in word])
        h, w = mask.shape
        px, py = col * stride, row * h
        shadow = np.zeros_like(mask)
        shadow[1:, 1:] = mask[:-1, :-1]
        pixels[py:py+h, px:px+w] = np.where(mask, ink, np.where(shadow, shade, clear))
    packed[:] = sum(pixels[:, n::4] << (4*n) for n in range(4))
