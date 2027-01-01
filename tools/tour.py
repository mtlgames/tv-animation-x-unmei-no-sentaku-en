"""Phase 8 QA tour runner for TV Animation X: Unmei no Sentaku (SLPS-03459).

Runs cold-boot emulator captures for every screen, graphics pack, string viewer block,
ending subtitle movie, flow screen, BIOS card manager, and stress save, then builds
readable contact sheets in --out (only sheet*.png, ready for qa_gate.py init).

Usage:
    python -X utf8 tools/tour.py --rom build/x_en.cue --out work/qa/tour --cover work/qa/cover
    python -X utf8 tools/tour.py --rom "rom/TV Animation X - Unmei no Sentaku (Japan).cue" --out work/qa/tour_jp
    python -X utf8 tools/tour.py --rom build/x_en.cue --out work/qa/tour --cover work/qa/cover title main_menu
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import pool

PY = [sys.executable, "-X", "utf8"]
EMU = [str(ROOT / "tools/skill.py"), "emu.py"]
SHEET = [str(ROOT / "tools/skill.py"), "sheet.py"]
CARD = [str(ROOT / "tools/debug/card.py")]
CARD_ROUTE = ("1750 -;12 circle;550 -;8 down;40 -;8 circle;80 -;"
              "10 left;80 -;10 left;80 -;10 left;100 -")


def rom_tag(rom: str) -> str:
    return "en" if "x_en" in Path(rom).name.lower() else "jp"


def png_width(path: Path) -> int:
    with path.open("rb") as f:
        head = f.read(24)
    return int.from_bytes(head[16:20], "big") if head[:4] == b"\x89PNG" else 0


def run_checked(cmd: list[str], log: Path, timeout: int = 300) -> int:
    return pool.run_cmd(cmd, str(log), timeout=timeout)


def make_sheets(pngs: list[Path], out_dir: Path, *, single: bool = False,
                crop: str | None = None, zoom: int | None = None,
                cols: int = 2, max_tiles: int = 4, div: int = 1) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("sheet*.png"):
        old.unlink()
    if not pngs:
        raise RuntimeError(f"no screenshots produced for {out_dir.name}")
    if single and len(pngs) == 1 and not crop and not zoom:
        shutil.copy2(pngs[0], out_dir / "sheet.png")
        return
    # Normalize mixed 320px/640px sets so every tile is readable at >=640px wide
    prepared: list[Path] = []
    if zoom is None and crop is None and any(png_width(p) <= 360 for p in pngs):
        norm_dir = pngs[0].parent / "_norm"
        norm_dir.mkdir(exist_ok=True)
        for p in pngs:
            if png_width(p) <= 360:
                zp = norm_dir / p.name
                subprocess.run([*PY, *SHEET, str(p), "--zoom", "2", "--out", str(zp)],
                               cwd=ROOT, check=True, capture_output=True)
                prepared.append(zp)
            else:
                prepared.append(p)
    else:
        prepared = list(pngs)

    cmd = [*PY, *SHEET, *[str(p) for p in prepared], "--cols", str(cols),
           "--max", str(max_tiles), "--changed", "0", "--out", str(out_dir / "sheet.png")]
    if crop:
        cmd += ["--crop", crop]
    if zoom:
        cmd += ["--zoom", str(zoom)]
    else:
        cmd += ["--div", str(div)]
    subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True)


# Every tour case: name -> dict describing how to capture and assemble sheets.
# Keep order stable: screens -> command lists -> viewers -> subtitles -> BIOS -> stress saves.
def build_cases(is_en: bool) -> dict[str, dict]:
    cases: dict[str, dict] = {
        "title": {
            "emu": ["--route", "tools/routes/boot.txt"],
            "pick": "final",
            "single": True,
        },
        "main_menu": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='main_menu'", "--frames", "2600"],
            "glob": "s*.png",
        },
        "autosave": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='autosave'", "--frames", "2600"],
            "glob": "s*.png",
            "zoom": 2,
        },
        "option": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='option'", "--frames", "2800"],
            "glob": "s*.png",
        },
        "mcard_empty": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='mcard_dialogs'", "--frames", "3200"],
            "glob": "s*.png",
            "zoom": 2,
        },
        "mcard_existing": {
            "emu": ["--sav", "work/saves/stress_max.mcd", "--script", "tools/debug/tour_helper.lua",
                    "--var", "TOUR='mcard_dialogs'", "--frames", "3200"],
            "glob": "s*.png",
            "zoom": 2,
        },
        "char_select": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='char_select'", "--frames", "4800"],
            "glob": "s*.png",
        },
        "vs_stages": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='vs_stages'", "--frames", "6000"],
            "glob": "s*.png",
        },
        "battle_flow": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_flow'", "--frames", "6400"],
            "glob": "s*.png",
        },
        # 6 battle-load pairs covering all 11 fighters on both P1 (0_LD00..0A) and P2 (0_LD10..1A)
        "battle_loads_a": {
            "multi": [
                ("p0_5", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=0", "--var", "P2=5", "--frames", "5200"]),
                ("p1_6", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=1", "--var", "P2=6", "--frames", "5200"]),
                ("p2_7", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=2", "--var", "P2=7", "--frames", "5200"]),
                ("p3_8", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=3", "--var", "P2=8", "--frames", "5200"]),
            ],
            "glob": "s*.png",
        },
        "battle_loads_b": {
            "multi": [
                ("p4_9", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=4", "--var", "P2=9", "--frames", "5200"]),
                ("p10_0", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=10", "--var", "P2=0", "--frames", "5200"]),
                ("p5_10", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=5", "--var", "P2=10", "--frames", "5200"]),
                ("p6_1", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=6", "--var", "P2=1", "--frames", "5200"]),
            ],
            "glob": "s*.png",
        },
        "battle_loads_c": {
            "multi": [
                ("p7_2", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=7", "--var", "P2=2", "--frames", "5200"]),
                ("p8_3", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=8", "--var", "P2=3", "--frames", "5200"]),
                ("p9_4", ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='battle_load_pair'", "--var", "P1=9", "--var", "P2=4", "--frames", "5200"]),
            ],
            "glob": "s*.png",
        },
        "tutorial_satsuki": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='tutorial_flow'", "--var", "GUIDE=0", "--frames", "5400"],
            "glob": "s*.png",
        },
        "tutorial_seiichiro": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='tutorial_flow'", "--var", "GUIDE=1", "--frames", "5400"],
            "glob": "s*.png",
        },
        "clear_heaven": {
            "emu": ["--script", "tools/debug/warp.lua", "--var", "SCENE='clear_heaven'", "--frames", "1900"],
            "pick": "final",
            "single": True,
        },
        "clear_earth": {
            "emu": ["--script", "tools/debug/warp.lua", "--var", "SCENE='clear_earth'", "--frames", "1900"],
            "pick": "final",
            "single": True,
        },
        "ending_still": {
            "emu": ["--script", "tools/debug/warp.lua", "--var", "SCENE='ending_still'", "--frames", "2300"],
            "pick": "final",
            "single": True,
        },
        "staff_roll": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='staff_roll'", "--frames", "4200"],
            "glob": "s*.png",
        },
        "gallery_hub": {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='gallery_hub'", "--frames", "3800"],
            "glob": "s*.png",
        },
        # String viewers (all 64 moves, all 16 real tutorial lesson layouts, all 415 credit lines)
        "view_moves": {
            "emu": ["--debugger", "--script", "tools/debug/viewer.lua", "--var", "VIEW='c_msg'",
                    "--var", "COVER=1", "--frames", "3200"],
            "glob": "c_*.png",
            "crop": "56,70,276,200",
            "zoom": 2,
            "max_tiles": 4,
            "cover": True,
        },
        "view_lessons": {
            "emu": ["--debugger", "--script", "tools/debug/viewer.lua", "--var", "VIEW='t_msg'",
                    "--var", "LESSONS=1", "--var", "VIA_MENU=1", "--var", "HOLD=10",
                    "--var", "COVER=1", "--frames", "5200"],
            "glob": "t_*.png",
            "zoom": 2,
            "max_tiles": 4,
            "cover": True,
        },
        "view_staff": {
            "emu": ["--script", "tools/debug/viewer.lua", "--var", "VIEW='staff'",
                    "--var", "COVER=1", "--frames", "3200"],
            "glob": "sr_*.png",
            "max_tiles": 4,
            "cover": True,
        },
        # Stress saves (cold boot with --sav, auto-load from Title)
        "stress_empty": {
            "emu": ["--sav", "work/saves/stress_empty.mcd", "--script", "tools/debug/tour_helper.lua",
                    "--var", "TOUR='stress_menu'", "--frames", "7600"],
            "glob": "s*.png",
        },
        "stress_partial": {
            "emu": ["--sav", "work/saves/stress_partial.mcd", "--script", "tools/debug/tour_helper.lua",
                    "--var", "TOUR='stress_menu'", "--frames", "7600"],
            "glob": "s*.png",
        },
        "stress_max": {
            "emu": ["--sav", "work/saves/stress_max.mcd", "--script", "tools/debug/tour_helper.lua",
                    "--var", "TOUR='stress_menu'", "--frames", "7600"],
            "glob": "s*.png",
        },
    }
    # All 11 fighters' Gallery Command Lists (1:1 full 640x480)
    for c in range(11):
        cases[f"gallery_cmd_{c:02d}"] = {
            "emu": ["--script", "tools/debug/tour_helper.lua", "--var", "TOUR='gallery_cmd'",
                    "--var", f"CHAR={c}", "--frames", "3600"],
            "glob": "s*.png",
            "single": True,
        }
    # EN-only captures (runtime subtitle hook + English BIOS card title)
    if is_en:
        for guide, name in enumerate(("satsuki", "seiichiro")):
            cases[f"voices_{name}"] = {
                "emu": ["--script", "tools/debug/tour_helper.lua", "--script", "tools/debug/voice_log.lua",
                        "--var", "TOUR='tutorial_flow'", "--var", f"GUIDE={guide}", "--var", "VOICES=1",
                        "--var", "COVER=1", "--frames", "18600"],
                "glob": "voice_*.png",
                "max_tiles": 4,
                "cover": True,
                "timeout": 900,
            }
        cases["subs_heaven"] = {
            "emu": ["--script", "tools/debug/warp.lua", "--script", "tools/debug/subs_shots.lua",
                    "--var", "SCENE='ending_heaven'", "--var", "COVER=1", "--frames", "9800"],
            "glob": "cue_*.png",
            "zoom": 2,
            "max_tiles": 4,
            "cover": True,
            "timeout": 420,
        }
        cases["subs_earth"] = {
            "emu": ["--script", "tools/debug/warp.lua", "--script", "tools/debug/subs_shots.lua",
                    "--var", "SCENE='ending_earth'", "--var", "COVER=1", "--frames", "10500"],
            "glob": "cue_*.png",
            "zoom": 2,
            "max_tiles": 4,
            "cover": True,
            "timeout": 420,
        }
        cases["bios_card"] = {
            "bios": True,
            "cover": True,
        }
    return cases


def case_key(rom_sha: str, name: str, spec: dict) -> str:
    h = hashlib.sha1()
    h.update(rom_sha.encode())
    h.update(name.encode())
    h.update(repr(spec).encode())
    for p in ("tools/debug/tour_helper.lua", "tools/debug/viewer.lua",
              "tools/debug/warp.lua", "tools/debug/subs_shots.lua", "tools/debug/voice_log.lua"):
        h.update((ROOT / p).read_bytes())
    return h.hexdigest()[:16]


def run_case(rom: str, name: str, spec: dict, raw_root: Path, out_root: Path,
             cover_root: Path | None) -> int:
    raw = raw_root / name
    shutil.rmtree(raw, ignore_errors=True)
    raw.mkdir(parents=True, exist_ok=True)
    out_dir = out_root / name
    timeout = spec.get("timeout", 300)

    if spec.get("bios"):
        # Capture fresh English save from this build, verify title, boot PS1 BIOS card manager
        save_dir = raw / "save"
        rc = run_checked([*PY, *EMU, rom, "--out", str(save_dir),
                          "--script", "tools/debug/warp.lua",
                          "--var", "SCENE='option_mcard_save'", "--var", "CONFIRM_SAVE=1",
                          "--frames", "2800"], raw / "save.log", timeout=timeout)
        if rc:
            return rc
        from debug.save import read_save
        import english
        want = english.full(english.script("english")["save_title"][0]["en"])
        _, title, _ = read_save((save_dir / "memcard1.mcd").read_bytes())
        if title != want:
            raise RuntimeError(f"bios_card: title {title!r} != {want!r}")
        bios_dir = raw / "bios"
        rc = run_checked([*PY, *CARD, rom, "--out", str(bios_dir),
                          "--sav", str(save_dir / "memcard1.mcd"),
                          "--route-str", CARD_ROUTE, "--smoke"], raw / "bios.log", timeout=timeout)
        if rc:
            return rc
        crop = raw / "title_crop.png"
        subprocess.run([*PY, *SHEET, str(bios_dir / "final.png"),
                        "--crop", "50,380,440,56", "--zoom", "2", "--out", str(crop)],
                       cwd=ROOT, check=True, capture_output=True)
        make_sheets([bios_dir / "final.png", crop], out_dir, cols=1, max_tiles=2, div=1)
        if cover_root is not None:
            cdir = cover_root / name
            cdir.mkdir(parents=True, exist_ok=True)
            (cdir / "log.txt").write_text("TEXT 40000\n", encoding="utf8")
        return 0

    pngs: list[Path] = []
    if "multi" in spec:
        for sub_name, emu_args in spec["multi"]:
            sub = raw / sub_name
            rc = run_checked([*PY, *EMU, rom, "--out", str(sub), *emu_args],
                             raw / f"{sub_name}.log", timeout=timeout)
            if rc:
                return rc
            pngs.extend(sorted(sub.glob(spec["glob"])))
    else:
        rc = run_checked([*PY, *EMU, rom, "--out", str(raw), *spec["emu"]],
                         raw / "run.log", timeout=timeout)
        if rc:
            return rc
        if spec.get("pick") == "final":
            pngs = [raw / "final.png"]
        else:
            pngs = sorted(raw.glob(spec["glob"]))

    make_sheets(
        pngs, out_dir,
        single=spec.get("single", False),
        crop=spec.get("crop"),
        zoom=spec.get("zoom"),
        cols=spec.get("cols", 2),
        max_tiles=spec.get("max_tiles", 4),
        div=spec.get("div", 1),
    )

    if cover_root is not None and spec.get("cover"):
        cdir = cover_root / name
        cdir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(raw / "log.txt", cdir / "log.txt")
    return 0


def file_sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="build/x_en.cue")
    ap.add_argument("--out", default="work/qa/tour")
    ap.add_argument("--cover", default=None, help="directory to collect textcover logs (e.g. work/qa/cover)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="rerun even if marker matches")
    ap.add_argument("cases", nargs="*", help="optional subset of case names")
    a = ap.parse_args(argv)

    rom_path = (ROOT / a.rom).resolve()
    bin_path = rom_path.with_suffix(".bin")
    rom_sha = file_sha1(bin_path if bin_path.exists() else rom_path)
    is_en = rom_tag(a.rom) == "en"
    all_cases = build_cases(is_en)
    want = a.cases or list(all_cases)
    unknown = [c for c in want if c not in all_cases]
    if unknown:
        sys.exit(f"unknown cases: {unknown}\navailable: {list(all_cases)}")

    out_root = ROOT / a.out
    raw_root = ROOT / "work/qa/_raw" / rom_tag(a.rom)
    cover_root = ROOT / a.cover if a.cover else None
    if cover_root is not None:
        cover_root.mkdir(parents=True, exist_ok=True)
        if (ROOT / "build/strings.tsv").exists():
            shutil.copy2(ROOT / "build/strings.tsv", cover_root / "strings.tsv")

    def safe_run(name: str) -> int:
        try:
            rc = run_case(a.rom, name, all_cases[name], raw_root, out_root, cover_root)
            print(f"[{rom_tag(a.rom)}] {name}: {'ok' if rc == 0 else f'exit {rc}'}", flush=True)
            return rc
        except Exception as e:
            print(f"[{rom_tag(a.rom)}] {name}: ERROR {e}", file=sys.stderr, flush=True)
            return 1

    results = pool.run_pool(
        want,
        safe_run,
        workers=a.jobs,
        key=None if a.force else (lambda name: case_key(rom_sha, name, all_cases[name])),
        marker=None if a.force else (lambda name: out_root / name / ".done"),
    )
    failed = [name for name, status in results.items() if status not in ("ok", "skipped")]
    print(f"tour ({rom_tag(a.rom)}): {len(want) - len(failed)}/{len(want)} ok"
          + (f", FAILED: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
