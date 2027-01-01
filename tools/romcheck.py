"""Writes outside allowed places: build/x_en's unpacked files against the original's (build.py --identity)."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
EXE = "SLPS_034.59"
# Archive members the translation may change anywhere (text, fonts, pictures). Sizes never change.
MEMBERS = {f"0_{n}" for n in (
    "ASAVE.D C.MSG CL00.D CL01.D CS00.D G000.D G001.D G002.D MCMSG.D OP00.D SR00.D TT00.D TT01.D LDT0.D LDT1.D "
    "GP000.D GP100.D GP200.D GP300.D GP400.D GP500.D GP600.D GP700.D GP800.D GP900.D GPA00.D "
    "LD00.D LD01.D LD02.D LD03.D LD04.D LD05.D LD06.D LD07.D LD08.D LD09.D LD0A.D "
    "LD10.D LD11.D LD12.D LD13.D LD14.D LD15.D LD16.D LD17.D LD18.D LD19.D LD1A.D").split()} | {"2_TEACH.D"}
# Members that grow or may change only in places: how much each grows, and the file offsets.
OVERLAYS = {
    "2_T.MSG": (0x1800, [(0, 0x800)]),                           # tutorial text, then spoken lines and their code
    "1_PFS.B": (0x1000, [(0x510, 0x588), (0x7A0, 0x7D4),          # sprite table, save title
                         (0x50B8, 0x50D8), (0x19454, 0x19770),    # asm/english.asm
                         (0x26ADC, 0x2983C)]),                    # staff pool and pointers
    "1_PFM.B": (0, [(0x3FD2C, 0x3FD30),                           # asm/voices.asm
                    (0x41054, 0x41058), (0x41788, 0x4178C),       # tutorial prompt centring
                    (0x43718, 0x439A4), (0x44EB8, 0x44EE8)]),     # asm/english.asm
}


def changed(a, b):
    import numpy as np
    return np.nonzero(np.frombuffer(a, np.uint8) != np.frombuffer(b, np.uint8))[0]


def check(old, new, exe_ranges):
    problems = []
    for top in ("tree", "assets"):
        a, b = ({p.relative_to(d / top).as_posix() for p in (d / top).rglob("*") if p.is_file()} for d in (old, new))
        problems += [f"{top}/{f}: only in one build" for f in sorted(a ^ b)]
        for name in sorted(a & b):
            if name.endswith("PSY2.D"):  # checked member by member under assets/
                continue
            x, y = (old / top / name).read_bytes(), (new / top / name).read_bytes()
            if x == y:
                continue
            member = name[5:] if top == "assets" else None  # "0419_1_PFS.B" -> "1_PFS.B"
            if member in MEMBERS:
                grown, ranges = 0, None
            elif member in OVERLAYS:
                grown, ranges = OVERLAYS[member]
            elif name == EXE:
                grown, ranges = 0, exe_ranges
            else:
                problems.append(f"{top}/{name}: must not change")
                continue
            if len(y) != len(x) + grown:
                problems.append(f"{name}: size {len(x)} -> {len(y)}")
            elif ranges is not None:  # bytes past the original end are covered by the size check
                stray = [i for i in changed(x, y[:len(x)]) if not any(lo <= i < hi for lo, hi in ranges)]
                if stray:
                    problems.append(f"{name}: {len(stray)} bytes changed outside the allowed ranges, first {stray[0]:#x}")
    return problems


if __name__ == "__main__":
    off = lambda lo, hi: (lo - 0x8000F800, hi - 0x8000F800)
    ranges = [off(0x80019E64, 0x8001A0D4),  # msg_draw: 8-bit cells, tutorial subtitle stubs
              off(0x8002534C, 0x80025350),  # speech key-on, through note_line
              off(0x80027380, 0x80027384),  # movie slice upload hook
              off(0x80027484, 0x8002748C),  # movie frame number hook
              off(0x8001B724, 0x8001B728),  # 1_PFS.B init, through the payload's copy stub
              (0xBF3C, 0xE45C)]  # archive sector numbers
    problems = check(ROOT / "work/disc-identity", ROOT / "work/disc-x_en", ranges)
    print("\n".join(problems) or "Only allowed files and ranges changed.")
    sys.exit(bool(problems))
