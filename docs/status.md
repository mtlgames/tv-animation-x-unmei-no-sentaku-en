# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: next (Phase 7 passed 2026-12-31). `build.py` now makes the full English disc.
- **Done:**
  - Phase 7 passed 2026-12-31: English text, 237 pictures and 21 movie subtitles in the default build (`docs/re/media.md` §Subtitle hook); `tools/romcheck.py` gates what may change. All 27 warp states regenerated (28/28 with the save); all 21 cues shot and read; battle by buttons matches the original disc; menus reload after a battle.
  - Phase 7 review fixes (2026-12-31): `tools/check.py` now runs tests, lint, box gate, build and `romcheck.py`; `romcheck.py` lists the exact 52 archive members and the overlay byte ranges; `build.py` checks the three patched binaries' SHA-1 first. Phase 7 check exits 0, disc unchanged. Not done (Minor): ending movie under `--debugger`, `FlushCache`.
  - Phase 0 (setup) passed 2026-12-30: repo wired, emulator/BIOS/mkpsxiso/armips/xdelta3 fetched, `emu.py --selfcheck` passed, `tools/routes/boot.txt` reaches the title screen, disc unpack+repack byte-identical (`tests/test_disc.py`).
  - Phase 1 (research and recon) passed 2026-12-30:
    - `docs/re/disc.md`, `docs/re/text.md`, `docs/re/graphics.md`, `docs/re/media.md`, `glossary.md` complete and verified.
  - Phase 2 (debug tool) passed 2026-12-30:
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 27 scenes reached from cold boot (Title, Auto-Save, Main Menu, Character Select, Char Moves / Direct Key `0_C.MSG`, VS Select, Battle Load, Battle, Pause, VS Result, Tutorial Satsuki/Seiichiro/Menu `2_T.MSG`, Clear Heaven/Earth, Ending Still, Ending Heaven/Earth FMVs, Staff Roll, Gallery + Command List, Option + Game/Ctrl/Sound/Memory Card/Save prompt), with `GOD=1`, `FAST=1`, `CHAR`, `P2_CHAR`, `STAGE`, `CONFIRM_SAVE=1`. All 27 states + proof PNGs generated in `work/states/`.
    - `tools/debug/save_layout.md` + `tools/debug/save.py` + `tests/test_save.py`: full PS1 Memory Card (`BISLPS-03459-X`) 17-block XOR-checksummed save format documented, CLI `inspect`/`edit`, unit tests passing (`tools/check.py`). Real `work/saves/base.mcd` captured from game and edited into `work/saves/unlocked.mcd` (all 11 fighters, all 344/344 gallery items, 99999 pts), verified auto-loading on cold boot via `--sav-cases` (`0x8002855A=0xFF`, `28/28 ok`).
    - `tools/debug/viewer.lua`: renders any string id in the game's own renderer with `TEXT <group>:<hex>` logging for all three text tables — `0_C.MSG` (64/64 verified), `2_T.MSG` (24/24 verified), and Staff Roll (415 lines via `SR_BASE`, verified).
    - `docs/re/graphics.md`: live 3D battle intro (`2_PM*.H`) visually verified 100% English (`READY` / `GO`), no Japanese 3D text.
  - Phase 3 (identity build) passed 2026-12-30:
    - Both build modes unpack all 791 `PSY2.D` members to `work/disc-<name>/assets/`, then rebuild the archive and EXE sector table. See `docs/re/disc.md` for hashes and the two trailing records.
    - `python -X utf8 build.py --identity` compared the raw BIN byte for byte with both original tracks. `tools/check.py` passed all 6 tests, including archive and EXE SHA-1 checks, relocation, padding, size mismatch and overflow. The regular `build/x_en.cue` passed the cold-boot smoke test at the title screen (`work/qa/smoke/final.png`). Both BINs had SHA-1 `9cfa6017a8579b39c90779c6ae2f01e131b6aa83`.
  - Phase 4 (extract) passed 2026-12-30:
    - `python -X utf8 tools/extract.py check` verified 504 records against a fresh unpack of the original dump. All 10,685 bytes of text and terminators roundtrip with no unknown glyphs or unexplained gaps. `tools/check.py` passed 13 tests.
    - `script/` holds 64 moves, 24 tutorial entries, 415 credit lines (103 spacers) and the Shift-JIS save title. See `docs/re/text.md` for the JSON fields, control codes, font page order, alignment and 50-byte in-place title limit. The gallery command lists also have bitmap-only text.
  - Phase 5 (engine spike and marker build) passed 2026-12-30:
    - `python -X utf8 tools/markers.py check` passed. All 401 nonempty IDs rendered, including the 25-character M:0000 save in the BIOS. The 103 staff spacers stay blank. Original message tails were write-watched. All printable ASCII and double spaces passed the glyph tour. The 13 layouts in `docs/boxes.tsv` passed `boxes.py` with zero problems.
    - `tools/check.py` passed 19 tests. `build/x_en.cue` cold-booted to the title. Its BIN matched `build/markers.bin` (SHA-1 `3f41a0456202889685a029909036bf0f0cfce147`). The earlier `work/states/` files still have original code and VRAM. Regenerate states on the new build before using them.
  - Phase 6 (translate) passed 2026-12-30:
    - `python -X utf8 tools/batches.py lint`: 881 entries (moves, tutorial, staff roll, save title, picture labels, command lists, 21 movie subtitles in `script/fmv.tsv`), 0 problems. `tools/markers.py english`: 0 width problems.
    - `lint` also fails when a chapter's text differs from what the story pass read: after a script edit, run `batches.py chapters`, `qa_gate.py init`, and review the changed chapters again.
    - `python -X utf8 tools/gfx.py` redraws all 237 pictures into `work/gfx/` and fails if an id in `docs/re/graphics_ids.txt` is missing (see `docs/re/graphics.md`). Checked by eye on the before/after sheets only, not yet in the game.
    - Codex reviewed all four chapters for accuracy, then again as a story pass: every chapter `ok`, Minors fixed or waived in `docs/polish.md`.
    - The phase review's findings are fixed: "TV" in the staff roll's copyright notice, Korean staff names given name first, the two checks above, and whole HEAVEN / EARTH emblems on five command lists. `F:2:09` has speaker `?` (Fuma or Kamui).
- **Next:** Phase 8.
  1. Set its check (`qa_gate.py` through `tools/skill.py`), tour the warp states, dialogue crops at `--zoom 2`.
  2. **Battle, pause, VS result, tutorial: do not trust the warp shots** (garbled or blank on some runs, on the original disc too). Use `tools/routes/battle.txt` or extend it; fix `warp.lua` if a button route can't reach a scene.
  3. Look first at: the widened Arashi seal on the Clear screen, `HEAVEN`/`EARTH` on the command lists, tutorial button plates, the credits (the staff roll shot looks sparse beside its still).
  4. Ending subtitles: `tools/debug/subs_shots.lua` after `warp.lua` shoots all 21.
- **Emulator slots:** the 8 machine-wide slots can stay full for 20-35 minutes at a time; queue emulator runs in the background and do static work meanwhile.
- **Open bugs:** none.
- **Waiting on the user:** nothing that stops work. Three defaults to overrule if you disagree, D9 to D11 in `docs/decisions.md`: doubled names shown once, the faded command-list emblem redrawn as HEAVEN / EARTH, voice clips outside the two ending movies left without subtitles. One subtitle rests on a mumbled word: `F:1:04`, "20 parfaits".
