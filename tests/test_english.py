"""Check the byte streams independently of the PS1 drawing loops."""
import struct
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import english
from latin import ASCII, glyph


@pytest.mark.parametrize("width", [6, 9, 12])
def test_font(width):
    cells = [glyph(c, width) for c in ASCII]
    assert not cells[0].any()
    assert len({cell.tobytes() for cell in cells}) == 95
    for cell in cells:
        assert cell.shape[1] == width
        assert not cell[:, -1].any()  # room for shadow even on the widest letter


@pytest.mark.parametrize("mode", ["markers", "glyphs", "english"])
def test_packed(mode):
    rows = english.script(mode)
    for group in ("c_msg", "t_msg"):
        data = english.msg(rows[group])
        assert len(data) == 2048
        count, = struct.unpack_from("<H", data)
        assert count == len(rows[group])
        for row, offset in zip(rows[group], struct.unpack_from(f"<{count}H", data, 2)):
            start = offset + 2
            assert "".join(ASCII[i] for i in data[start:data.index(255, start)]) == row["en"]

    data, words = english.staff(rows["staff"])
    assert len(words) <= 254
    assert words[:95] == list(ASCII)
    size = english.TABLE - english.POOL
    assert len(data) == size + 415 * 4
    pos = 0
    for row, address in zip(rows["staff"], struct.unpack_from("<415I", data, size)):
        assert address == english.BASE + english.POOL + pos
        end = data.index(255, pos, size)
        assert "".join("{tab}" if i == 254 else words[i] for i in data[pos:end]) == row["en"].replace(english.MERGED, "")
        pos = end + 1
    assert len(english.full(rows["save_title"][0]["en"]).encode("shift_jis")) <= 50  # LIMIT["card"] full-width letters
    if mode == "glyphs":
        for group in ("c_msg", "t_msg", "staff"):
            text = "".join(r["en"] for r in rows[group])
            assert "W  W" + ASCII in text


def test_reject_invalid_text():
    rows = english.script("markers")
    for group, index, en in (("staff", 68, "A{tab}B"), ("staff", 32, "visible"),
                             ("staff", 2, "Z"*25 + "{tab}B"), ("c_msg", 1, "A\nB"),
                             ("t_msg", 2, "A"*14), ("save_title", 0, "A"*26)):
        row = dict(rows[group][index], en=en)
        with pytest.raises(ValueError, match=row["id"]):
            english.columns(row)
