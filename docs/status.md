# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build — next (Phase 2 passed 2026-12-30). The build packs the disc unpatched so far.
- **Done:**
  - Phase 0 (setup) passed 2026-12-30: repo wired, emulator/BIOS/mkpsxiso/armips/xdelta3 fetched, `emu.py --selfcheck` passed, `tools/routes/boot.txt` reaches the title screen, disc unpack+repack byte-identical (`tests/test_disc.py`).
  - Phase 1 (research and recon) passed 2026-12-30:
    - `docs/re/disc.md`, `docs/re/text.md`, `docs/re/graphics.md`, `docs/re/media.md`, `glossary.md` complete and verified.
  - Phase 2 (debug tool) passed 2026-12-30:
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 27 scenes reached from cold boot (Title, Auto-Save, Main Menu, Character Select, Char Moves / Direct Key `0_C.MSG`, VS Select, Battle Load, Battle, Pause, VS Result, Tutorial Satsuki/Seiichiro/Menu `2_T.MSG`, Clear Heaven/Earth, Ending Still, Ending Heaven/Earth FMVs, Staff Roll, Gallery + Command List, Option + Game/Ctrl/Sound/Memory Card/Save prompt), with `GOD=1`, `FAST=1`, `CHAR`, `P2_CHAR`, `STAGE`, `CONFIRM_SAVE=1`. All 27 states + proof PNGs generated in `work/states/`.
    - `tools/debug/save_layout.md` + `tools/debug/save.py` + `tests/test_save.py`: full PS1 Memory Card (`BISLPS-03459-X`) 17-block XOR-checksummed save format documented, CLI `inspect`/`edit`, unit tests passing (`tools/check.py`). Real `work/saves/base.mcd` captured from game and edited into `work/saves/unlocked.mcd` (all 11 fighters, all 344/344 gallery items, 99999 pts), verified auto-loading on cold boot via `--sav-cases` (`0x8002855A=0xFF`, `28/28 ok`).
    - `tools/debug/viewer.lua`: renders any string id in the game's own renderer with `TEXT <group>:<hex>` logging for all three text tables — `0_C.MSG` (64/64 verified), `2_T.MSG` (24/24 verified), and Staff Roll (415 lines via `SR_BASE`, verified).
    - `docs/re/graphics.md`: live 3D battle intro (`2_PM*.H`) visually verified 100% English (`READY` / `GO`), no Japanese 3D text.
- **Next:** Phase 3 (Identity build). The disc half already passes (`tests/test_disc.py`); implement `PSY2.D` unpack + byte-identical repack (updating directory/sector table if needed, identity mode matching original `PSY2.D` SHA-1) and wire into `build.py` + tests.
- **Emulator slots:** the 8 machine-wide slots can stay full for 20-35 minutes at a time; queue emulator runs in the background and do static work meanwhile.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
