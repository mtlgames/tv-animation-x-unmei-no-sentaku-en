"""Ending-movie subtitles: script/fmv.tsv -> data for the runtime hook in asm/subs.asm."""
import struct
import subprocess
from pathlib import Path

from latin import ASCII, glyph

ROOT = Path(__file__).resolve().parents[1]
RECORDS = 0x8002824C  # movie table, 20 bytes each: OP, ED_1, ED_2
FPS = 15
WIDTH = 312           # widest line, leaving room for the 2px outline
TOPS = {1: (204,), 2: (184, 204)}


def font():
    """95 glyphs of 8 rows (bit 0 = left) plus the advance."""
    out = []
    for ch in ASCII:
        rows = glyph(ch, 9)[1:17:2, :8]  # undo the row doubling; the hook doubles again
        cols = rows.any(axis=0).nonzero()[0]
        if len(cols):
            rows = rows[:, cols[0]:cols[-1] + 1]
            advance = rows.shape[1] + 1
        else:
            advance = 5
        bits = [sum(1 << x for x, on in enumerate(row) if on) if len(cols) else 0 for row in rows]
        out.append(bytes(bits + [advance]))
    return out


def rows():
    lines = (ROOT / "script/fmv.tsv").read_text("utf8").splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"), strict=True)) for line in lines[1:]]


def data():
    glyphs = font()
    cues, text, last = bytearray(), bytearray(), {}
    for row in rows():
        movie = int(row["id"].split(":")[1])
        start, end = (round(float(row[k]) * FPS) + 1 for k in ("start", "end"))
        if not last.get(movie, 0) <= start < end:
            raise ValueError(f"{row['id']}: overlaps or ends before it starts")
        last[movie] = end
        parts = row["en"].split("\\n")
        cues += struct.pack("<4H", (RECORDS + 20 * movie) & 0xFFFF, start, end, len(text))
        for top, line in zip(TOPS[len(parts)], parts, strict=True):
            codes = bytes(ASCII.index(c) for c in line)
            width = sum(glyphs[c][8] for c in codes) - 1
            if not codes or width > WIDTH:
                raise ValueError(f"{row['id']}: line is {width}px, 1..{WIDTH} fits: {line!r}")
            text += bytes([(320 - width) // 4, top]) + codes + b"\xff"
        text += b"\xff"
    return bytes(cues) + bytes(8), bytes(text), b"".join(glyphs)


def insert(tree, assets):
    pfs, = assets.glob("????_1_PFS.B")
    if pfs.stat().st_size != 0x2E000:
        raise ValueError("1_PFS.B: the payload goes at its original end, 0x2E000")
    work = ROOT / "work/subs"
    work.mkdir(parents=True, exist_ok=True)
    args = []
    for name, blob in zip(("cue", "text", "font"), data()):
        (work / f"{name}.bin").write_bytes(blob)
        args += ["-strequ", f"{name}_file", work / f"{name}.bin"]
    subprocess.run([ROOT / "tools/armips/armips.exe", ROOT / "tools/asm/subs.asm", "-erroronwarning",
                    "-strequ", "exe_file", tree / "SLPS_034.59", "-strequ", "pfs_file", pfs, *args], check=True)
