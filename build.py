"""Build build/x_en.cue + .bin from the dump in rom/ (checked against rom.sha1 first).

    python -X utf8 build.py              -> build/x_en.cue
    python -X utf8 build.py --identity   -> build/identity.cue, verified against both original tracks
"""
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


def verify_identity(image):
    """mkpsxiso writes both tracks into a single raw BIN."""
    tracks = sorted((ROOT / "rom").glob("*(Track ?).bin"))
    if len(tracks) != 2:
        raise ValueError("expected two original tracks")
    with image.open("rb") as new:
        for track in tracks:
            with track.open("rb") as old:
                while chunk := old.read(1 << 24):
                    if new.read(len(chunk)) != chunk:
                        raise ValueError(f"{track.name} differs before {old.tell():#x}")
        if new.read(1):
            raise ValueError("unexpected data after Track 2")
    print("Both tracks are byte-identical to the original dump.")


def build(name="x_en", patch=True):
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
        pass  # phases 5-7 edit archive members in assets/ and standalone files in tree/
    archive.repack(tree, assets)
    run(MKPSXISO, "-y", "-o", f"build/{name}.bin", "-c", f"build/{name}.cue", disc / "layout.xml")
    cue = ROOT / "build" / f"{name}.cue"
    if not patch:
        verify_identity(cue.with_suffix(".bin"))
    return cue


if __name__ == "__main__":
    print(build("identity", patch=False) if "--identity" in sys.argv[1:] else build())
