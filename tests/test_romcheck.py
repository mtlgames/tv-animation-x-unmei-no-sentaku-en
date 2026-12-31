"""The write-range gate rejects strays in overlays and changes to untouched members."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import romcheck


def test_ranges(tmp_path):
    for side in ("old", "new"):
        (tmp_path / side / "tree").mkdir(parents=True)
        (tmp_path / side / "assets").mkdir()
    old = bytes(0x45000)
    ok, stray = bytearray(old), bytearray(old)
    ok[0x43718] = 1
    stray[0x7EC] = 1
    for name, new in (("0001_1_PFM.B", ok), ("0002_1_PFS.B", stray + bytes(0x1000)), ("0003_0_GP099.D", stray)):
        (tmp_path / "old/assets" / name).write_bytes(old)
        (tmp_path / "new/assets" / name).write_bytes(new)
    problems = romcheck.check(tmp_path / "old", tmp_path / "new", [])
    assert [p.split(":")[0] for p in problems] == ["0002_1_PFS.B", "assets/0003_0_GP099.D"]
