# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate — next (Phase 5 passed 2026-12-30). The default build contains IDs and test text. Japanese bitmap labels and movies are unchanged.
- **Done:**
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
- **Next:** Phase 6. Adapt the skill's batch tooling to `script/*.json` and the per-ID and per-column limits in `tools/english.py`. Read the Phase 5 section of `docs/re/text.md`. Preserve tabs, spacers, and the save filename. Use `tools/markers.py english` for the translated width gate and `build.py --english` for insertion. Switch the default once the script is populated. Include graphic redraws from `docs/re/graphics.md` (the C/T/staff font cells are already handled), voiced movies per `docs/re/media.md`, and independent Codex reviews. Set the Phase 6 check to cover its full done-when.
- **Emulator slots:** the 8 machine-wide slots can stay full for 20-35 minutes at a time; queue emulator runs in the background and do static work meanwhile.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
