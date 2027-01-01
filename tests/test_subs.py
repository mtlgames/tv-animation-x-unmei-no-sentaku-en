import struct
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import subs


def test_every_spoken_tutorial_line_is_packed():
    strings, first = subs.voice_data()  # raises on a long line, a gap or banks that differ between guides
    assert len(strings) == 3 * len(subs.voice_rows()) == 3 * 86
    assert list(first) == [0, 5, 7, 10, 12, 14, 18, 23, 24, 28, 30, 32, 34, 38]  # programs in the 4_TC*.V banks
    for i, row in enumerate(subs.voice_rows()):
        parts = strings[3 * i:3 * i + 3]
        assert parts[2] and " ".join(filter(None, parts)) == row["en"] and max(map(len, parts)) <= 36


def test_every_cue_is_packed():
    cues, text, font = subs.data()  # raises on overlap or a line wider than the screen
    assert len(cues) == 8 * (len(subs.rows()) + 1) and cues[-8:] == bytes(8)
    assert len(font) == 95 * 9
    assert len(cues) + len(text) + len(font) < 0xC00  # leaves room for the code in the 0xFC0 payload
    for i in range(len(subs.rows())):
        record, start, end, at = struct.unpack_from("<4H", cues, 8 * i)
        assert record in (0x8260, 0x8274) and start < end and at < len(text)
