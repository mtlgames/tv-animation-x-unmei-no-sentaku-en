"""Writes outside allowed places: build/x_en's unpacked files against the original's (build.py --identity)."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
EXE = "SLPS_034.59"
# Archive members the translation may change (text, fonts, pictures, the two overlays). Sizes never change.
MEMBERS = ("ASAVE", "C.MSG", "CL0", "CS00", "G00", "GP", "LD", "MCMSG", "OP00", "SR00", "TT0",
           "PFM.B", "PFS.B", "T.MSG", "TEACH.D")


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
            if top == "assets" and any(name[7:].startswith(m) for m in MEMBERS):
                grown = 0x1000 if name.endswith("1_PFS.B") else 0  # the subtitle payload
                if len(y) != len(x) + grown:
                    problems.append(f"{name}: size {len(x)} -> {len(y)}")
            elif name == EXE:
                if len(y) != len(x):
                    problems.append(f"{EXE}: size {len(x)} -> {len(y)}")
                    continue
                stray = [i for i in changed(x, y) if not any(lo <= i < hi for lo, hi in exe_ranges)]
                if stray:
                    problems.append(f"{EXE}: {len(stray)} bytes changed outside the allowed ranges, first {stray[0]:#x}")
            else:
                problems.append(f"{top}/{name}: must not change")
    return problems


if __name__ == "__main__":
    off = lambda lo, hi: (lo - 0x8000F800, hi - 0x8000F800)
    ranges = [off(0x80019E64, 0x8001A0D4),  # msg_draw: 8-bit cells
              off(0x80027380, 0x80027384),  # movie slice upload hook
              off(0x80027484, 0x80027488),  # movie frame number hook
              off(0x8001B724, 0x8001B728),  # 1_PFS.B init, through the payload's copy stub
              (0xBF3C, 0xE45C)]  # archive sector numbers
    problems = check(ROOT / "work/disc-identity", ROOT / "work/disc-x_en", ranges)
    print("\n".join(problems) or "Only allowed files and ranges changed.")
    sys.exit(bool(problems))
