"""PSY2.D: a headerless archive. Its table is in the EXE at file offset TABLE: 9-byte NUL-padded name, u8 directory, u16 start
sector, sorted by sector; a file runs up to the next entry's start. No compression at this level.

    python -X utf8 tools/archive.py TREE            list files
    python -X utf8 tools/archive.py TREE --out DIR  extract them as DIR/NNNN_<directory>_NAME
    python -X utf8 tools/archive.py TREE --pack DIR  rebuild PSY2.D and update the EXE sector table
"""
import argparse
import re
import struct
from pathlib import Path

EXE, ARC = "SLPS_034.59", "PSY2.D"
TABLE, SECTOR = 0xBF3C, 2048
RECORD = struct.Struct("<9sBH")
NAME = re.compile(rb"[A-Z0-9_]+(\.[A-Z0-9_]+)?\0*")


def _directory(exe):
    """Return entries and the sector count from the blank record before the terminator."""
    out, pos = [], TABLE
    while pos + RECORD.size <= len(exe):
        raw, folder, sector = RECORD.unpack_from(exe, pos)
        if (not out and sector != 0) or (out and sector <= out[-1][1]):
            raise ValueError(f"invalid start sector {sector} at {pos:#x}")
        if raw == bytes(9) and folder == 4 and out:
            end = pos + RECORD.size
            if exe[end:end + RECORD.size] != RECORD.pack(b"", 0xff, 0):
                raise ValueError("missing PSY2.D directory terminator")
            return out, sector
        if not NAME.fullmatch(raw) or folder > 4:
            raise ValueError(f"invalid PSY2.D entry at {pos:#x}")
        out.append((f"{folder}_" + raw.rstrip(b"\0").decode("ascii"), sector))
        pos += RECORD.size
    raise ValueError("truncated PSY2.D directory")


def table(exe):
    """[("<directory>_<name>", start sector)] in disc order."""
    return _directory(exe)[0]


def files(tree):
    """[(index, name, bytes)] for every table entry."""
    entries, sectors = _directory((Path(tree) / EXE).read_bytes())
    data = (Path(tree) / ARC).read_bytes()
    if len(data) != sectors * SECTOR:
        raise ValueError(f"PSY2.D size disagrees with EXE: expected {sectors} sectors")
    ends = [s for _, s in entries[1:]] + [sectors]
    return [(i, n, data[s * SECTOR:e * SECTOR]) for i, ((n, s), e) in enumerate(zip(entries, ends))]


def unpack(tree, out):
    out.mkdir(parents=True, exist_ok=True)
    for i, name, body in files(tree):
        (out / f"{i:04d}_{name}").write_bytes(body)


def repack(tree, source):
    """Keep the EXE's exact order, names and directories. Only sector words may change."""
    exe = bytearray((tree / EXE).read_bytes())
    entries = table(exe)
    data = bytearray()
    for i, (name, _) in enumerate(entries):
        path = source / f"{i:04d}_{name}"
        body = path.read_bytes()
        if not body:
            raise ValueError(f"empty archive entry: {path}")
        start = len(data) // SECTOR
        if start + (len(body) + SECTOR - 1) // SECTOR > 0xffff:
            raise ValueError(f"PSY2.D exceeds 65535 sectors at {name}")
        struct.pack_into("<H", exe, TABLE + i * RECORD.size + 10, start)
        data.extend(body)
        data.extend(bytes(-len(body) % SECTOR))
    struct.pack_into("<H", exe, TABLE + len(entries) * RECORD.size + 10, len(data) // SECTOR)
    (tree / ARC).write_bytes(data)
    (tree / EXE).write_bytes(exe)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path)
    mode.add_argument("--pack", type=Path)
    args = parser.parse_args()
    if args.out:
        unpack(args.tree, args.out)
    elif args.pack:
        repack(args.tree, args.pack)
    else:
        for i, name, body in files(args.tree):
            print(i, name, len(body))
