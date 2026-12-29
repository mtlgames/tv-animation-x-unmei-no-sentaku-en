# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool — next (Phase 1 passed 2026-12-30). The build packs the disc unpatched so far.
- **Done:**
  - Phase 0 (setup) passed 2026-12-30: repo wired, emulator/BIOS/mkpsxiso/armips/xdelta3 fetched, `emu.py --selfcheck` passed, `tools/routes/boot.txt` reaches the title screen, disc unpack+repack byte-identical (`tests/test_disc.py`).
  - Phase 1 (research and recon) passed 2026-12-30:
    - `docs/re/disc.md`: verified `PSY2.D` loader (`0x80010BD8`/`0x80010D74`/`0x80010DA0`/`0x80047A40`, zero hardcoded sectors/sizes outside `0xBF3C`), overlay RAM layout (`1_PFS.B` / `1_PFM.B` load at `0x8009C520`, `1_PFR.B` at `0x800E8800`, `1_P*_*.B` at `0x800E9800`, `1_WLD*.B` at `0x800FFD00`, `heep_top = 0x8012CA00`), BSS vs free-space candidates, `.D` container format (all 373 non-character `.D` packs are raw back-to-back TIMs with zero headers/gaps), `lzss0.01` (`2_PM*.H` 3D models only), and built-in **`Debug MENU`** in `1_PFS.B` (`0x800A0FC0`, 12 modes at `0x800C1EC8`).
    - `docs/re/text.md`: verified all 4 text systems — shared `.MSG` engine (`0x80019E48`/`0x80019E64`, font struct `0x800203F0`, no control codes, `0xFFFF` terminator) driving `0_C.MSG` (64 moves, font `0_CS00.D#55` 18×18) and `2_T.MSG` (24 tutorial lines, font `2_TEACH.D#51` 12×12); Staff Roll credits in `1_PFS.B` (`0x800B5908`, 415 lines at `0x800C56E0` / `0x800C2FFC..0x800C56DE`, `0_SR00.D#00..#05`); Memory Card save title in `1_PFS.B` `+0x7A0` (Shift-JIS). Confirmed 0 BIOS `Krom2RawAdd` calls and unused `0_FONT.TIM`/`2_FONT.TIM`.
    - `docs/re/graphics.md`: full graphics-text survey of all 791 archive files — 236 live Japanese TIMs (with complete duplicate-copy map catching `0_G001.D`, `0_G002.D`, `0_LDT1.D`, `2_TEACH.D`), all 270 `GP*.D` scanned (only 11 command-list pages `GP000..GPA00.D` have JP UI text), all 465 unique stage TIMs verified clean.
    - `docs/re/media.md`: verified `STR/OP.STR` (OP song, no dialogue), `STR/ED_1.STR` & `STR/ED_2.STR` (voiced endings needing runtime GPU English subtitles via movie player at `0x80026894`/`0x8002824C`), all 8 `XA/*.XA` banks, and no prior English patch.
    - `glossary.md`: populated with official English *X* names, stages, factions, and terms per D1/D2.
- **Next:** Phase 2 (Debug tool). Build `tools/debug/warp.lua`, `tools/debug/scenes.tsv`, and a string viewer (reaching Title, Main Menu, Mode Select, Character Select/Move List, Tutorial, Battle, Pause Menu, VS Result, Clear Heaven/Earth, Endings 1/2 + stills, Staff Roll, Gallery + Command Lists, Option, Memory Card / Auto-Save). Leverage the built-in `Debug MENU` (`1_PFS.B` `0x800A0FC0`, 12 modes at `0x800C1EC8`) and verify `scene_states.py regen` exits 0. Also check `2_PM*.H` 3D battle text in live battle screenshots.
- **Emulator slots:** the 8 machine-wide slots can stay full for 20-35 minutes at a time; queue emulator runs in the background and do static work meanwhile.
- **Phase 3 note:** the disc half already passes (`tests/test_disc.py`); what's left there is writing `PSY2.D` back from its unpacked files byte-identically.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
