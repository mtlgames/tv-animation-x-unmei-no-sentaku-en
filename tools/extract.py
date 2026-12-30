"""Extract the four original text groups, or verify script/ against a fresh disc unpack.

    python -X utf8 tools/extract.py dump [--lang en]    JSON by group on stdout
    python -X utf8 tools/extract.py check

No command writes to script/. IDs match the C/T/S logs in tools/debug/viewer.lua.
"""
import argparse
import json
import struct
import sys
import tempfile
from pathlib import Path

import archive
import check_rom
from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
import build

PFS_BASE = 0x8009C520
STAFF_START, STAFF_TABLE, STAFF_COUNT = 0x26ADC, 0x291C0, 415
TITLE_START, TITLE_STOP = 0x7A0, 0x7D4
MESSAGES = {
    "c_msg": ("0_C.MSG", "C", 64, 0x3B6),
    "t_msg": ("2_T.MSG", "T", 24, 0x1CC),
}


def original():
    check_rom.check()
    if build.MKPSXISO is None:
        sys.exit("missing dumpsxiso: python -X utf8 tools/skill.py fetch_emu.py mkpsxiso")
    (ROOT / "work").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as folder:
        tree = Path(folder) / "tree"
        build.run(build.MKPSXISO.with_name("dumpsxiso.exe"), "-n", "-x", tree, build.CUE)
        return extract(archive.files(tree))


def row(key, ptr, offset, size, group, text):
    return dict(id=key, ptr=ptr, offset=offset, bytes=size, box=group, jp=text)


def decode_lines(data, group, prefix, pointers, start, stop, alignment):
    """Regenerate the pool sequentially. Each pointer must land at the next free byte."""
    table = Table.load(ROOT / "tbl" / f"{group}.tbl")
    pool = bytearray()
    rows = []
    for index, (ptr, offset) in enumerate(pointers):
        key = f"{prefix}:{index:04X}"
        if offset != start + len(pool) or offset >= stop:
            raise ValueError(f"{key}: pointer {ptr:#x} targets {offset:#x}, expected {start + len(pool):#x}")
        text, size = table.decode(data, offset, maxlen=stop - offset)
        if "[" in text or not text.endswith("{end}"):
            raise ValueError(f"{key}: unmapped glyph or missing end in {text!r}")
        body = table.encode(text)
        if body != data[offset:offset + size]:
            raise ValueError(f"{key}: roundtrip failed at {offset:#x}")
        pool.extend(body)
        pool.extend(bytes(-len(pool) % alignment))
        rows.append(row(key, ptr, offset, size, group, text.removesuffix("{end}")))
    if len(pool) != stop - start or pool != data[start:stop]:
        raise ValueError(f"{group}: incomplete text coverage or nonzero alignment padding")
    return rows


def messages(data, group):
    _, prefix, count, stop = MESSAGES[group]
    if len(data) != archive.SECTOR or struct.unpack_from("<H", data)[0] != count or any(data[stop:]):
        raise ValueError(f"{group}: unexpected length, count or sector padding")
    offsets = struct.unpack_from(f"<{count}H", data, 2)
    pointers = [(2 + i * 2, 2 + value) for i, value in enumerate(offsets)]
    return decode_lines(data, group, prefix, pointers, 2 + count * 2, stop, 2)


def staff(data):
    addresses = struct.unpack_from(f"<{STAFF_COUNT}I", data, STAFF_TABLE)
    pointers = [(STAFF_TABLE + i * 4, addr - PFS_BASE) for i, addr in enumerate(addresses)]
    return decode_lines(data, "staff", "S", pointers, STAFF_START, STAFF_TABLE, 4)


def save_title(data):
    slot = data[TITLE_START:TITLE_STOP]
    raw, nul, padding = slot.partition(b"\0")
    text = raw.decode("shift_jis")
    if len(raw) != 50 or not nul or padding != b"\0" or text.encode("shift_jis") + b"\0\0" != slot:
        raise ValueError("save title: expected 50 Shift-JIS bytes, NUL and a zero pad")
    return [row("M:0000", None, TITLE_START, len(raw) + 1, "save_title", text)]


def extract(files):
    assets = {name: data for _, name, data in files}
    groups = {group: messages(assets[name], group) for group, (name, *_) in MESSAGES.items()}
    groups["staff"] = staff(assets["1_PFS.B"])
    groups["save_title"] = save_title(assets["1_PFS.B"])
    return groups


def check(groups, script=ROOT / "script"):
    for group, source in groups.items():
        path = script / f"{group}.json"
        entries = json.loads(path.read_text(encoding="utf-8"))
        if len(entries) != len(source):
            raise ValueError(f"{path}: expected {len(source)} rows, got {len(entries)}")
        for expected, actual in zip(source, entries):
            for field, value in expected.items():
                if field not in actual or actual[field] != value:
                    raise ValueError(f"{path}: {expected['id']} {field} differs from original")
        size = sum(entry["bytes"] for entry in source)
        print(f"{group}: {len(source)} rows, {size} bytes including terminators, coverage and roundtrip OK")


def dump(groups, lang):
    for group, entries in groups.items():
        for entry in entries:
            if lang in entry or lang in ("max", "status", "notes"):
                raise ValueError(f"reserved language field: {lang}")
            entry[lang] = ""
            entry["max"] = 50 if group == "save_title" else None
            entry["status"] = "todo" if entry["jp"] else "spacer"
            entry["notes"] = ""
    print(json.dumps(groups, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("dump").add_argument("--lang", default="en")
    commands.add_parser("check")
    args = parser.parse_args()
    if args.command == "check":
        check(original())
    else:
        dump(original(), args.lang)
