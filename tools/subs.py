"""Runtime subtitles: script/fmv.tsv (ending movies, asm/subs.asm) and script/voices.tsv (tutorial speech, asm/voices.asm)."""
import json
import struct
import subprocess
import textwrap
from pathlib import Path

import english
from latin import ASCII, glyph

ROOT = Path(__file__).resolve().parents[1]
RECORDS = 0x8002824C  # movie table, 20 bytes each: OP, ED_1, ED_2
FPS = 15
WIDTH = 312           # widest line, leaving room for the 2px outline
TOPS = {1: (204,), 2: (184, 204)}
BANKS = 14            # tutorial sample banks a guide: introduction, lessons 1..13
VOICE_MAX = english.LIMIT["voice"]  # letters a tutorial row: 6px each, between the gauge (x 22) and the guide's portrait (x 240)
VOICE_ROWS = 3        # bottom row just above the lesson title
VOICE_X, VOICE_TOP = -29, 16  # middle and top of the rows, from the screen's centre
VOICE_RAISED = {6, 12}  # banks whose lesson draws a PSY Gauge label over the bottom rows: two rows higher
UNPLAYED = {"00:1", "00:2", "00:3", "00:4", "13:4"}  # bank:program no lesson asks for (docs/re/media.md)
MSG_SIZE = 8192      # 2_T.MSG with the tutorial's lines and code (2048 originally)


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


def rows(name="fmv"):
    lines = (ROOT / f"script/{name}.tsv").read_text("utf8").splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"), strict=True)) for line in lines[1:]]


def voice_rows():
    """Tutorial lines, V:<guide>:<bank>:<program>: 0 Seiichiro then 1 Satsuki, both with the same banks."""
    return rows("voices")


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


def wrap(text):
    """The fewest rows of VOICE_MAX letters that hold the line, as even as they can be."""
    rows = textwrap.wrap(text, VOICE_MAX, break_long_words=False, break_on_hyphens=False)
    even = (textwrap.wrap(text, w, break_long_words=False, break_on_hyphens=False) for w in range(8, VOICE_MAX))
    return next((r for r in even if len(r) == len(rows) and max(map(len, r)) <= VOICE_MAX), rows)


def voice_data():
    """(VOICE_ROWS strings a line, empty ones first; each bank's first line number)."""
    strings, first, banks = [], [], ([], [])
    for row in voice_rows():
        _, guide, bank, program = row["id"].split(":")
        mine = banks[int(guide)]
        if int(program) == 0:
            first.append(len(mine))
        if (int(bank), int(program)) != (len(first) - 1 - BANKS * int(guide), len(mine) - first[-1]):
            raise ValueError(f"{row['id']}: out of order")
        mine.append(row["id"][3:])
        parts = wrap(row["en"])
        if not 0 < len(parts) <= VOICE_ROWS or max(map(len, parts)) > VOICE_MAX or set(row["en"]) - set(ASCII):
            raise ValueError(f"{row['id']}: 1..{VOICE_ROWS} rows of {VOICE_MAX} ASCII letters: {parts}")
        strings += [""] * (VOICE_ROWS - len(parts)) + parts
    if banks[0] != banks[1] or len(first) != 2 * BANKS:
        raise ValueError("voices.tsv: both guides need the same banks and programs")
    return strings, bytes(first[:BANKS])


def assemble(source, work, blobs, **files):
    args = []
    for name, blob in blobs.items():
        (work / f"{name}.bin").write_bytes(blob)
        args += ["-strequ", f"{name}_file", work / f"{name}.bin"]
    for name, value in files.items():
        args += ["-equ", name, str(value)] if isinstance(value, int) else ["-strequ", name, value]
    subprocess.run([ROOT / "tools/armips/armips.exe", ROOT / "tools/asm" / source, "-erroronwarning", *args], check=True)


def insert(tree, assets):
    pfs, pfm, message = (next(assets.glob(f"????_{n}")) for n in ("1_PFS.B", "1_PFM.B", "2_T.MSG"))
    if pfs.stat().st_size != 0x2E000:
        raise ValueError("1_PFS.B: the payload goes at its original end, 0x2E000")
    work = ROOT / "work/subs"
    work.mkdir(parents=True, exist_ok=True)
    exe = tree / "SLPS_034.59"
    assemble("subs.asm", work, dict(zip(("cue", "text", "font"), data())), exe_file=exe, pfs_file=pfs)

    captions = json.loads((ROOT / "script/t_msg.json").read_text("utf8"))
    strings, first = voice_data()
    table = captions + [{"en": s} for s in strings]
    code = (sum(len(r["en"]) + 3 for r in table) + 2 + 3) & ~3  # right after the strings
    message.write_bytes(english.msg(table, MSG_SIZE))
    tops = struct.pack(f"{BANKS}b", *(VOICE_TOP - 32 * (b in VOICE_RAISED) for b in range(BANKS)))
    assemble("voices.asm", work, {"first": first, "tops": tops}, exe_file=exe, pfm_file=pfm, msg_file=message,
             CODE=code, T_ROWS=len(captions), LINES=len(strings) // VOICE_ROWS // 2, ROWS=VOICE_ROWS,
             MIDDLE=VOICE_X)
    if message.stat().st_size != MSG_SIZE:
        raise ValueError("2_T.MSG: the tutorial's lines and code do not fit")
