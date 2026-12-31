"""Disc identity and PSY2.D sector-table tests."""
import hashlib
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
    # The identity build compares the complete BIN with the two original tracks.
    out = build.build("identity", patch=False).with_suffix(".bin")
    try:
        tree = ROOT / "work/disc-identity/tree"
        assert len(list((tree.parent / "assets").iterdir())) == 791
        assert len(archive.table((tree / archive.EXE).read_bytes())) == 791
        with (tree / archive.ARC).open("rb") as f:
            assert hashlib.file_digest(f, "sha1").hexdigest() == "91722f8f84c5d7b6439721ae83efd4454fa78a21"
        assert hashlib.sha1((tree / archive.EXE).read_bytes()).hexdigest() == "74f35f5be5b79e9003ed02b9bf32f042d1711e31"
    finally:
        out.unlink(missing_ok=True)
        out.with_name(f"{out.stem}_track2.bin").unlink(missing_ok=True)
        out.with_suffix(".cue").unlink(missing_ok=True)


@pytest.fixture
def small_archive(tmp_path):
    record = archive.RECORD.pack
    exe = (bytes(archive.TABLE) + record(b"C.MSG", 0, 0) + record(b"TITLE.V", 4, 1)
           + record(b"", 4, 2) + record(b"", 0xff, 0) + b"after")
    (tmp_path / archive.EXE).write_bytes(exe)
    (tmp_path / archive.ARC).write_bytes(b"A" * 2048 + b"B" * 2048)
    archive.unpack(tmp_path, tmp_path / "assets")
    return tmp_path


def test_resize(small_archive):
    tree = small_archive
    original = (tree / archive.EXE).read_bytes()
    member = tree / "assets/0000_0_C.MSG"
    member.write_bytes(member.read_bytes() + b"!")
    archive.repack(tree, tree / "assets")
    expected = bytearray(original)
    expected[archive.TABLE + 12 + 10] = 2  # TITLE.V start
    expected[archive.TABLE + 24 + 10] = 3  # sector count before the 0xff terminator
    assert (tree / archive.EXE).read_bytes() == expected
    assert archive.files(tree) == [
        (0, "0_C.MSG", b"A" * 2048 + b"!" + bytes(2047)),
        (1, "4_TITLE.V", b"B" * 2048),
    ]


def test_sector_overflow(small_archive, monkeypatch):
    tree = small_archive
    # Lower sector size to exercise the u16 limit with a small input.
    monkeypatch.setattr(archive, "SECTOR", 1)
    (tree / "assets/0000_0_C.MSG").write_bytes(bytes(65535 - 2048 + 1))
    original = (tree / archive.EXE).read_bytes()
    with pytest.raises(ValueError, match="65535"):
        archive.repack(tree, tree / "assets")
    assert (tree / archive.EXE).read_bytes() == original
    assert (tree / archive.ARC).stat().st_size == 4096


def test_wrong_sector_count(small_archive):
    (small_archive / archive.ARC).write_bytes(bytes(4095))
    with pytest.raises(ValueError, match="size disagrees"):
        archive.files(small_archive)
