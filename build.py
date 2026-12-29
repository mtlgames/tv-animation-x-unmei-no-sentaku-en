"""Build build/x_en.cue + .bin from the dump in rom/ (checked against rom.sha1 first).

    python -X utf8 build.py              -> build/x_en.cue
    python -X utf8 build.py --identity   -> build/identity.cue, nothing patched (tests/test_disc.py compares it)
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import check_rom

CUE = "rom/TV Animation X - Unmei no Sentaku (Japan).cue"
MKPSXISO = next((ROOT / "tools/mkpsxiso").glob("**/mkpsxiso.exe"), None)


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"{cmd[0]} failed ({r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}")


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
    if patch:
        pass  # phases 5-7 write the English files into disc/tree here
    run(MKPSXISO, "-y", "-o", f"build/{name}.bin", "-c", f"build/{name}.cue", disc / "layout.xml")
    return ROOT / "build" / f"{name}.cue"


if __name__ == "__main__":
    print(build("identity", patch=False) if "--identity" in sys.argv[1:] else build())
