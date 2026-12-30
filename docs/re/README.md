# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc.md](disc.md) | disc layout, `PSY2.D` loader, EXE/overlay RAM map, `.D` containers, LZSS, free space, built-in Debug MENU | verified (free-space candidates marked guess until write-watched) |
| [text.md](text.md) | `.MSG` engine (`0_C.MSG`, `2_T.MSG`), Staff Roll credits (`1_PFS.B` + `0_SR00.D`), Memory Card save title, fonts (`0_CS00.D#55`, `2_TEACH.D#51`) | verified |
| [graphics.md](graphics.md), [graphics_ids.txt](graphics_ids.txt) (inventory `tools/gfx.py` enforces) | full Phase-1 graphics-text survey (236 live JP TIMs, duplicate map, all 270 `GP*.D` & 465 stage TIMs audited) | verified (`4_P*.D` / `2_PM*.H` confirmed in Phase 2/8 emulator tour) |
| [media.md](media.md) | STR movies (`OP`, `ED_1`, `ED_2` voiced endings), XA audio banks (`*.XA`/`*.XCH`), prior-work research | verified |
