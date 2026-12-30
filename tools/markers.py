"""Phase 5. check rebuilds and cold boots both test images. verify reuses the shots."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

from debug.save import read_save
from english import LIMIT, ROOT, columns, full, groups, script
from latin import glyph

OUT = Path("work/qa")
PY = [sys.executable, "-X", "utf8"]
EMU = ["tools/skill.py", "emu.py"]
BOXES = "docs/boxes.tsv"
CARD_ROUTE = ("1750 -;12 circle;550 -;8 down;40 -;8 circle;80 -;"
              "10 left;80 -;10 left;80 -;10 left;100 -")


def run(*args):
    subprocess.run([*PY, *args], cwd=ROOT, check=True)


def capture():
    jobs = []
    for mode in ("markers", "glyphs"):
        run("build.py", "--" + mode)
        for folder, view in (("moves", "c_msg"), ("staff", "staff"), ("lessons", "t_msg")):
            args = ["--debugger", "--script", "tools/debug/viewer.lua", "--frames", "3200",
                    "--var", f"VIEW='{view}'"]
            if view != "staff":
                args.extend(["--var", "WATCH_MSG=1"])
            if view == "t_msg":
                args.extend(["--var", "LESSONS=1", "--var", "HOLD=10"])
            elif mode == "glyphs":
                args.extend(["--var", "END_ID=6" if view == "c_msg" else "END_ID=9"])
            jobs.append((mode, folder, args))
    jobs.extend([
        ("markers", "smoke", ["--route", "tools/routes/boot.txt", "--smoke"]),
        ("markers", "save", ["--script", "tools/debug/warp.lua", "--frames", "2800",
                             "--var", "SCENE='option_mcard_save'", "--var", "CONFIRM_SAVE=1"]),
        ("markers", "roll", ["--script", "tools/debug/warp.lua", "--frames", "2200",
                             "--var", "SCENE='staff_roll'", "--smoke"]),
    ])

    def boot(job):
        mode, folder, args = job
        dest = OUT / mode / folder
        run(*EMU, f"build/{mode}.cue", "--out", dest, *args)
        if folder == "save":
            run("tools/debug/card.py", "build/markers.cue", "--out", OUT / mode / "bios",
                "--sav", dest / "memcard1.mcd", "--route-str", CARD_ROUTE, "--smoke")

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(boot, jobs))


@lru_cache(maxsize=4)
def white(path):
    with Image.open(ROOT / path) as im:
        return np.asarray(im.convert("RGB")).min(axis=2) >= 240


def ink(path, key, text, x, y, advance):
    expected = np.hstack([glyph(ch, advance) for ch in text])
    h, w = expected.shape
    actual = white(path)[y:y+h, x:x+w]
    # A field in 480i can contain just one scanline of each doubled row.
    # Each stroke must be present on at least one field. Background art
    # behind transparent pixels is allowed.
    if actual.shape != expected.shape or not any(
            actual[field::2][expected[field::2]].all() for field in (0, 1)):
        raise ValueError(f"{path}: {key} missing ink at {x},{y}: {text!r}")


# (viewer page, left, top) for the 24 original draw calls, in ID order.
LESSONS = [
    (0, 248, 174), (1, 242, 188), (2, 396, 172), (3, 396, 172), (3, 396, 202),
    (4, 396, 172), (5, 396, 172), (6, 396, 188), (7, 354, 174), (7, 354, 192),
    (8, 250, 156), (8, 250, 174), (9, 250, 156), (9, 250, 174),
    (10, 396, 172), (11, 396, 172), (12, 378, 174), (12, 378, 192),
    (13, 378, 174), (13, 378, 202), (14, 396, 174), (14, 396, 202),
    (15, 378, 174), (15, 378, 192),
]


def verify(mode):
    dest = OUT / mode
    rows = script(mode)
    stress = mode == "glyphs"
    for i, r in enumerate(rows["c_msg"][:7 if stress else 64]):
        start = i // 7 * 7
        path = dest / "moves" / f"c_{start:03}_{min(start+6, 63):03}.png"
        ink(path, r["id"], r["en"], 74, 112 + i%7 * 20, 9)
        if i == 0:
            ink(path, r["id"], r["en"], 80, 82, 9)
    for r, (page, x, y) in zip(rows["t_msg"], LESSONS, strict=True):
        ink(dest / "lessons" / f"t_{page:03}.png", r["id"], r["en"], x, y, 6)
    for i, r in enumerate(rows["staff"][:10 if stress else 415]):
        start = i // 10 * 10
        path = dest / "staff" / f"sr_{start:03}_{min(start+9,414):03}.png"
        for x, part in zip((20, 320), columns(r)):
            ink(path, r["id"], part, x, 34 + i%10 * 42, 12)
    if stress:
        print("Printable ASCII and double spaces rendered on all three font paths.")
        return
    for group, folder in (("c_msg", "moves"), ("t_msg", "lessons"), ("staff", "staff")):
        log = (ROOT / dest / folder / "log.txt").read_text("utf8").splitlines()
        found = {line[5:] for line in log if line.startswith("TEXT ")}
        if group != "staff" and not any(s.startswith("WATCH_MSG ") for s in log):
            raise ValueError(f"missing write watch for {group}")
        if found != {r["id"] for r in rows[group]} or f"VIEW_DONE {group}" not in log:
            raise ValueError(f"incomplete {group} tour")
    _, title, _ = read_save((ROOT / dest / "save/memcard1.mcd").read_bytes())
    if title != full(rows["save_title"][0]["en"]):
        raise ValueError(f"wrong save title: {title!r}")
    bios = white(dest / "bios/final.png")
    if not all(bios[393:424, x:x+10].any() for x in (74, 450)):
        raise ValueError("BIOS title boundary strokes missing")
    print(f"All marker lines visible. Card title: {title}")


def width_gate(mode):
    boxes = (ROOT / BOXES).read_text("utf8").splitlines()
    limits = {r[0]: int(r[2]) for r in (s.split("\t") for s in boxes if s and not s.startswith("#"))}
    if limits != LIMIT:
        raise ValueError("docs/boxes.tsv and encoder limits disagree")
    path = ROOT / OUT / f"{mode}.tsv"
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf8") as f:
        for table in script(mode).values():
            for r in table:
                if not columns(r):
                    continue
                jp = r["jp"].removesuffix("{tab}").split("{tab}")
                for g, src, en in zip(groups(r), jp, columns(r), strict=True):
                    key = r["id"] + ("#2" if g == "right" else "")
                    if mode == "markers" and len(en) != limits[g]:
                        raise ValueError(f"{key} does not fill {g}")
                    print(key, g, src, en, sep="\t", file=f)
                    if g == "move":
                        print(key + "#2", "header", src, en, sep="\t", file=f)
    run("tools/skill.py", "boxes.py", path, BOXES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "verify", "english"))
    action = parser.parse_args().action
    if action == "check":
        capture()
    if action != "english":
        verify("markers")
        verify("glyphs")
    width_gate("english" if action == "english" else "markers")
