"""PSY2.D: a headerless archive. Its table is in the EXE at file offset TABLE: 9-byte NUL-padded name, u8 directory, u16 start
sector, sorted by sector; a file runs up to the next entry's start. No compression at this level.

    python -X utf8 tools/archive.py TREE            list files
    python -X utf8 tools/archive.py TREE --out DIR  extract them as DIR/NNNN_<directory>_NAME
"""
import re
import struct
import sys
from pathlib import Path

EXE, ARC = "SLPS_034.59", "PSY2.D"
TABLE, SECTOR = 0xBF3C, 2048
NAME = re.compile(rb"[A-Z0-9_]+(\.[A-Z0-9_]+)?\0*")


def table(exe):
    """[("<directory>_<name>", start sector)]; stops at the first record that isn't a name with a rising sector."""
    out, pos = [], TABLE
    while True:
        raw, folder, sector = struct.unpack_from("<9sBH", exe, pos)
        if not NAME.fullmatch(raw) or (out and sector < out[-1][1]):
            return out
        out.append((f"{folder}_" + raw.rstrip(b"\0").decode("ascii"), sector))
        pos += 12


def files(tree):
    """[(index, name, bytes)] for every table entry."""
    entries = table((Path(tree) / EXE).read_bytes())
    data = (Path(tree) / ARC).read_bytes()
    ends = [s for _, s in entries[1:]] + [len(data) // SECTOR]
    return [(i, n, data[s * SECTOR:e * SECTOR]) for i, ((n, s), e) in enumerate(zip(entries, ends))]


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    for i, name, body in files(sys.argv[1]):
        if out:
            (out / f"{i:04d}_{name}").write_bytes(body)
        else:
            print(i, name, len(body))
