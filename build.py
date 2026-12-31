"""Build build/x_en.cue + .bin from the dump in rom/ (checked against rom.sha1 first).

    python -X utf8 build.py              -> build/x_en.cue (English text, pictures, movie subtitles)
    python -X utf8 build.py --markers    -> build/markers.cue
    python -X utf8 build.py --glyphs     -> build/glyphs.cue
    python -X utf8 build.py --identity   -> build/identity.cue, verified against both original tracks
"""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import archive
import check_rom

CUE = "rom/TV Animation X - Unmei no Sentaku (Japan).cue"
MKPSXISO = next((ROOT / "tools/mkpsxiso").glob("**/mkpsxiso.exe"), None)


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"{cmd[0]} failed ({r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}")


def split_tracks(image, cue):
    """Split mkpsxiso's combined BIN into Redump-layout Track 1 (.bin) and Track 2 (_track2.bin)."""
    tracks = sorted((ROOT / "rom").glob("*(Track ?).bin"))
    if len(tracks) != 2:
        raise ValueError("expected two original tracks")
    t2_orig = tracks[1]
    t2_size = t2_orig.stat().st_size
    total = image.stat().st_size
    if total <= t2_size:
        raise ValueError(f"{image.name} smaller than Track 2 ({total} <= {t2_size})")
    t1_size = total - t2_size
    t2_out = image.with_name(f"{image.stem}_track2.bin")
    with image.open("r+b") as full, t2_orig.open("rb") as orig2, t2_out.open("wb") as out2:
        full.seek(t1_size)
        while chunk := full.read(1 << 24):
            if chunk != orig2.read(len(chunk)):
                raise ValueError("Track 2 differs from the original dump")
            out2.write(chunk)
        full.truncate(t1_size)
    cue.write_text(
        f'FILE "{image.name}" BINARY\r\n'
        f'  TRACK 01 MODE2/2352\r\n'
        f'    INDEX 01 00:00:00\r\n'
        f'FILE "{t2_out.name}" BINARY\r\n'
        f'  TRACK 02 AUDIO\r\n'
        f'    INDEX 00 00:00:00\r\n'
        f'    INDEX 01 00:02:00\r\n',
        encoding="utf8",
        newline="",
    )


def verify_identity(image):
    """Compare rebuilt Track 1 (and Track 2, already verified by split_tracks) with the original dump."""
    tracks = sorted((ROOT / "rom").glob("*(Track ?).bin"))
    if len(tracks) != 2:
        raise ValueError("expected two original tracks")
    with image.open("rb") as new, tracks[0].open("rb") as old:
        while chunk := old.read(1 << 24):
            if new.read(len(chunk)) != chunk:
                raise ValueError(f"{tracks[0].name} differs before {old.tell():#x}")
        if new.read(1):
            raise ValueError("unexpected data after Track 1")
    print("Both tracks are byte-identical to the original dump.")


def build(name="x_en", patch=True, mode="english"):
    if MKPSXISO is None:
        sys.exit("mkpsxiso missing: python -X utf8 tools/skill.py fetch_emu.py mkpsxiso")
    check_rom.check()
    # -x and -s stay relative: dumpsxiso writes the tree path into the XML, and mkpsxiso resolves it from there.
    disc = Path("work") / f"disc-{name}"
    shutil.rmtree(ROOT / disc, ignore_errors=True)
    (ROOT / disc).mkdir(parents=True)
    (ROOT / "build").mkdir(exist_ok=True)
    run(MKPSXISO.with_name("dumpsxiso.exe"), "-x", disc / "tree", "-s", disc / "layout.xml", CUE)
    tree, assets = ROOT / disc / "tree", ROOT / disc / "assets"
    archive.unpack(tree, assets)
    if patch:
        # Every hook site is at a fixed address: refuse to patch anything but the original code.
        for path, sha1 in ((tree / "SLPS_034.59", "74f35f5be5b79e9003ed02b9bf32f042d1711e31"),
                           (next(assets.glob("????_1_PFM.B")), "0d55823eadffb0a6ae423000ba75d3308cc6f3ec"),
                           (next(assets.glob("????_1_PFS.B")), "7030faa4feb86a26cbd9101f3f2cacc755bbe8ee")):
            if hashlib.sha1(path.read_bytes()).hexdigest() != sha1:
                sys.exit(f"{path.name}: not the original bytes")
        import english
        english.insert(tree, assets, mode)
        if mode == "english":
            import gfx
            import subs
            gfx.insert(assets)
            subs.insert(tree, assets)
            english.export_qa()
    archive.repack(tree, assets)
    run(MKPSXISO, "-y", "-o", f"build/{name}.bin", "-c", f"build/{name}.cue", disc / "layout.xml")
    cue = ROOT / "build" / f"{name}.cue"
    split_tracks(cue.with_suffix(".bin"), cue)
    if not patch:
        verify_identity(cue.with_suffix(".bin"))
    return cue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for option in ("identity", "markers", "glyphs"):
        modes.add_argument("--" + option, action="store_true")
    args = parser.parse_args()
    if args.identity:
        print(build("identity", patch=False))
    elif args.markers or args.glyphs:
        mode = "glyphs" if args.glyphs else "markers"
        print(build(mode, mode=mode))
    else:
        print(build())
