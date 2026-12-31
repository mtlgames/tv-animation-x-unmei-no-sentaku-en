"""Verify the release build has no debug tool or marker build compiled in."""
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    # 1. romcheck guarantees only the exact allowed release files and overlay/EXE ranges changed.
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/romcheck.py"], cwd=ROOT)
    if r.returncode:
        return r.returncode

    assets = ROOT / "work/disc-x_en/assets"
    c_msg = next(assets.glob("????_0_C.MSG")).read_bytes()
    t_msg = next(assets.glob("????_2_T.MSG")).read_bytes()
    pfm = next(assets.glob("????_1_PFM.B")).read_bytes()

    # 2. Verify marker strings are absent (IS_ENGLISH=1, not --markers/--glyphs).
    # In our 8-bit ASCII-32 encoding, "[C:0000]" is bytes [59, 35, 26, 16, 16, 16, 16, 61].
    def enc(s: str) -> bytes:
        return bytes(ord(c) - 32 for c in s)

    for name, blob, probe in (
        ("0_C.MSG", c_msg, "[C:0000]"),
        ("2_T.MSG", t_msg, "[T:0000]"),
    ):
        if enc(probe) in blob:
            print(f"FAIL {name}: contains marker string {probe!r}")
            return 1

    # 3. Verify IS_ENGLISH=1 tutorial prompt centering instructions in 1_PFM.B.
    # ori a0, zero, 0xffcd (0x3404ffcd) at +0x41054; ori a0, zero, 0xffd3 (0x3404ffd3) at +0x41788.
    w1, = struct.unpack_from("<I", pfm, 0x41054)
    w2, = struct.unpack_from("<I", pfm, 0x41788)
    if w1 != 0x3404FFCD or w2 != 0x3404FFD3:
        print(f"FAIL 1_PFM.B: IS_ENGLISH centering hooks missing ({w1:#010x}, {w2:#010x})")
        return 1

    print("debug_off: ok (release hooks verified, no debug/marker code present)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
