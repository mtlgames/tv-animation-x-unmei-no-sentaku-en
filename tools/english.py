"""English text insertion, fixed-size archive members and overlays."""
from collections import Counter
import json
from pathlib import Path
import struct
import subprocess

from latin import ASCII, paint

ROOT = Path(__file__).resolve().parents[1]
BASE, POOL, TABLE = 0x8009C520, 0x26ADC, 0x291C0
GROUPS = {"c_msg": 64, "t_msg": 24, "staff": 415, "save_title": 1}
TUTORIAL = ("menu", "topic", *["button"]*6, "psy", "psy", *["lesson"]*4,
            "button", "button", "down", "down", "near", "near",
            "button", "button", "down", "down")
LIMIT = dict(move=24, header=24, menu=24, topic=26, button=13, psy=20, lesson=37,
             down=16, near=16, staff=48, left=24, right=24, card=25, voice=36)
# The disc credits each name twice, romaji then kanji. English uses the first row; this blanks the second.
MERGED = "{merged}"


def groups(row):
    k = row["id"]
    if k.startswith("T"):
        return (TUTORIAL[int(k[2:], 16)],)
    if k.startswith("S"):
        return ("left", "right") if "{tab}" in row["jp"] else ("staff",)
    return ("move",) if k.startswith("C") else ("card",)


def full(text):
    return "".join("\u3000" if c == " " else chr(ord(c) + 0xfee0) for c in text)


def marker(row):
    if not row["jp"]:
        return ""
    parts = []
    for group in groups(row):
        n = LIMIT[group]
        label = f"[{row['id']}] "
        parts.append(label + ("The quick brown fox jumps over 2 lazy dogs"[:n-len(label)-1]) + "|")
    return "{tab}".join(parts) + ("{tab}" if row["jp"].endswith("{tab}") else "")


def columns(row):
    en = row["en"]
    if not row["jp"]:
        if en:
            raise ValueError(f"{row['id']}: spacer changed")
        return []
    if en == MERGED:
        if not row["id"].startswith("S"):
            raise ValueError(f"{row['id']}: only a credit line can be merged")
        return []
    tail = "{tab}" if row["jp"].endswith("{tab}") else ""
    if not en.endswith(tail) or en.count("{tab}") != row["jp"].count("{tab}"):
        raise ValueError(f"{row['id']}: wrong tab controls")
    parts = en.removesuffix(tail).split("{tab}")
    for g, text in zip(groups(row), parts, strict=True):
        if not text.strip() or len(text) > LIMIT[g] or any(c not in ASCII for c in text):
            raise ValueError(f"{row['id']}: need 1..{LIMIT[g]} printable ASCII characters in {g}: {text!r}")
    return parts


def script(mode):
    result = {}
    for group, count in GROUPS.items():
        rows = json.loads((ROOT / "script" / (group + ".json")).read_text("utf8"))
        if len(rows) != count:
            raise ValueError(group)
        for row in rows:
            if mode != "english":
                row["en"] = marker(row)
            columns(row)
        result[group] = rows
    if mode == "glyphs":
        for name in ("c_msg", "t_msg", "staff"):
            remaining = "W  W" + ASCII
            for row in result[name]:
                if not remaining:
                    break
                parts = []
                for g in groups(row):
                    n = LIMIT[g]
                    parts.append(remaining[:n] or "Test")
                    remaining = remaining[n:]
                row["en"] = "{tab}".join(parts)
                columns(row)
    return result


def msg(rows, size=2048):
    data = bytearray(2 + 2 * len(rows))
    struct.pack_into("<H", data, 0, len(rows))
    for i, row in enumerate(rows):
        struct.pack_into("<H", data, 2 + 2*i, len(data) - 2)
        data.extend(ASCII.index(c) for c in row["en"])
        data.append(255)
    if len(data) > size:
        raise ValueError(f"MSG needs {len(data)} bytes, only {size} available")
    return data.ljust(size, b"\0")


def staff(rows):
    # Burn frequent pairs into spare cells to keep even fully filled markers
    # in the original pool. Prefer pairs on even boundaries to avoid overlap.
    counts = Counter(s[i:i+2] for r in rows for s in columns(r) for i in range(0, len(s)-1, 2))
    words = list(ASCII) + [pair for pair, _ in counts.most_common(254-len(ASCII))]
    codes = {w: i for i, w in enumerate(words)}
    data = bytearray()
    ptrs = bytearray()
    for row in rows:
        ptrs.extend(struct.pack("<I", BASE + POOL + len(data)))
        for n, s in enumerate(row["en"].replace(MERGED, "").split("{tab}")):
            if n:
                data.append(254)
            for i in range(0, len(s), 2):
                pair = s[i:i+2]
                if pair in codes:
                    data.append(codes[pair])
                else:
                    data.extend(codes[ch] for ch in pair)
        data.append(255)
    if len(data) > TABLE - POOL:
        raise ValueError(f"credits need {len(data)} bytes, only {TABLE-POOL} available")
    return data.ljust(TABLE-POOL, b"\0") + ptrs, words


def insert(tree, assets, mode):
    def member(name):
        path, = assets.glob("????_" + name)
        return path

    rows = script(mode)
    pfs, pfm = member("1_PFS.B"), member("1_PFM.B")
    subprocess.run([ROOT / "tools/armips/armips.exe", ROOT / "tools/asm/english.asm", "-erroronwarning",
                    "-equ", "IS_ENGLISH", "1" if mode == "english" else "0",
                    "-strequ", "exe_file", tree / "SLPS_034.59",
                    "-strequ", "pfs_file", pfs, "-strequ", "pfm_file", pfm], check=True)
    for group, name, image, index, advance, page in (
            ("c_msg", "0_C.MSG", "0_CS00.D", 55, 9, (960, 256)),
            ("t_msg", "2_T.MSG", "2_TEACH.D", 51, 6, (832, 0))):
        member(name).write_bytes(msg(rows[group]))
        data = bytearray(member(image).read_bytes())
        paint(data, index, ASCII, advance, page)
        member(image).write_bytes(data)
    packed, words = staff(rows["staff"])
    data = bytearray(pfs.read_bytes())
    data[POOL:TABLE + 415*4] = packed
    title = full(rows["save_title"][0]["en"]).encode("shift_jis")
    data[0x7a0:0x7d4] = title.ljust(52, b"\0")
    pfs.write_bytes(data)
    data = bytearray(member("0_SR00.D").read_bytes())
    for i, index in enumerate((1, 2, 4)):
        paint(data, index, words[i*100:i*100+100], 12, (640+64*i, 0))
    member("0_SR00.D").write_bytes(data)


def export_qa(out_dir=None):
    """Write build/text.tsv (for boxes.py and qa_gate.py) and build/strings.tsv (for textcover.py)."""
    out = Path(out_dir) if out_dir else ROOT / "build"
    out.mkdir(parents=True, exist_ok=True)
    rows = script("english")
    with (out / "text.tsv").open("w", encoding="utf8", newline="\n") as f:
        print("id", "group", "jp", "en", sep="\t", file=f)
        for table in rows.values():
            for r in table:
                if not columns(r):
                    continue
                jp = r["jp"].removesuffix("{tab}").split("{tab}")
                for g, src, en in zip(groups(r), jp, columns(r), strict=True):
                    key = r["id"] + ("#2" if g == "right" else "")
                    print(key, g, src, en, sep="\t", file=f)
                    if g == "move":
                        print(key + "#2", "header", src, en, sep="\t", file=f)
        import subs
        for r in subs.voice_rows():
            for n, en in enumerate(subs.wrap(r["en"]), 1):
                print(r["id"] + (f"#{n}" if n > 1 else ""), "voice", r["jp"], en, sep="\t", file=f)
    with (out / "strings.tsv").open("w", encoding="utf8", newline="\n") as f:
        print("# id", "hex_id", sep="\t", file=f)
        for i, r in enumerate(rows["c_msg"]):
            print(r["id"], f"{0x10000 + i:05X}", sep="\t", file=f)
        for i, r in enumerate(rows["t_msg"]):
            print(r["id"], f"{0x20000 + i:05X}", sep="\t", file=f)
        for i, r in enumerate(rows["staff"]):
            print(r["id"], f"{0x30000 + i:05X}", sep="\t", file=f)
        print(rows["save_title"][0]["id"], f"{0x40000:05X}", sep="\t", file=f)
        for r in subs.rows():
            _, movie, idx = r["id"].split(":")
            print(r["id"], f"{0x50000 + int(movie) * 0x100 + int(idx):05X}", sep="\t", file=f)
        for i, r in enumerate(subs.voice_rows()):
            if r["id"][4:] not in subs.UNPLAYED:
                print(r["id"], f"{0x60000 + i:05X}", sep="\t", file=f)
