"""Leftover-Japanese binary check for the release gate (Phase 9).

Scans SLPS_034.59, every MIPS code overlay (1_*.B), and every non-TIM/non-model/non-audio
member of PSY2.D in work/disc-x_en/ using the skill's jp_left.py --sjis, and verifies the
in-place Shift-JIS memory-card save title in 1_PFS.B holds only the translated English title.
"""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import english
from skill import SCRIPTS

JP_LEFT = Path(SCRIPTS) / "jp_left.py"
KNOWN_EXE = ROOT / "docs/jp_kept.txt"
SKIP_EXTS = {".D", ".TIM", ".V", ".M", ".MT", ".H", ".HD", ".DT"}
JP_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9f]")


def run_jp_left(path: Path, known: Path | None = None) -> int:
    cmd = [sys.executable, "-X", "utf8", str(JP_LEFT), str(path), "--sjis"]
    if known is not None:
        cmd += ["--known", str(known)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print(f"FAIL {path.relative_to(ROOT).as_posix()}:")
        print(r.stdout.strip())
        if r.stderr.strip():
            print(r.stderr.strip())
    return r.returncode


def main() -> int:
    disc = ROOT / "work/disc-x_en"
    exe = disc / "tree/SLPS_034.59"
    assets = disc / "assets"
    if not exe.is_file() or not assets.is_dir():
        sys.exit("work/disc-x_en missing: run build.py first")

    failed = 0
    checked = 0
    failed += bool(run_jp_left(exe, KNOWN_EXE))
    checked += 1

    for path in sorted(assets.iterdir()):
        if not path.is_file() or path.suffix.upper() in SKIP_EXTS:
            continue
        failed += bool(run_jp_left(path))
        checked += 1

    # Verify the Shift-JIS save title in 1_PFS.B matches the English script and has no kana/kanji.
    pfs = next(assets.glob("????_1_PFS.B"))
    raw = pfs.read_bytes()[0x7A0:0x7D4].split(b"\0", 1)[0]
    title = raw.decode("shift_jis")
    want = english.full(english.script("english")["save_title"][0]["en"])
    if title != want or JP_RE.search(title):
        print(f"FAIL 1_PFS.B save title: got {title!r}, expected {want!r}")
        failed += 1

    if failed:
        print(f"jp_check: {failed} failure(s) across {checked} scanned binaries")
        return 1
    print(f"jp_check: ok ({checked} binaries scanned, save title verified: {title})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
