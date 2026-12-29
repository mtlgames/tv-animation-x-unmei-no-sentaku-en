"""Unpack + repack with no edits gives the original disc back, byte for byte."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
import build

sys.path.append(str(ROOT / "tools"))
import archive

TRACKS = sorted((ROOT / "rom").glob("*(Track ?).bin"))


@pytest.mark.skipif(not TRACKS or build.MKPSXISO is None, reason="needs the dump and mkpsxiso")
def test_identity():
    assert len(TRACKS) == 2
    out = build.build("identity", patch=False).with_suffix(".bin")
    try:
        assert out.stat().st_size == sum(t.stat().st_size for t in TRACKS)
        with open(out, "rb") as new:  # mkpsxiso writes both tracks into one file
            for track in TRACKS:
                with open(track, "rb") as old:
                    while chunk := old.read(1 << 24):
                        assert new.read(len(chunk)) == chunk, f"{track.name} differs before {old.tell():#x}"
        # the archive's files cover PSY2.D end to end, in order
        tree = ROOT / "work/disc-identity/tree"
        entries = archive.files(tree)
        assert len(entries) == 791
        assert b"".join(body for _, _, body in entries) == (tree / archive.ARC).read_bytes()
    finally:
        out.unlink(missing_ok=True)
