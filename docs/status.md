# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, started. Phase 0 (setup) passed 2026-12-30. The build packs the disc unpatched so far.
- **Done:** repo wired (hook, `rom.sha1`, `build.py`, `tools/check.py`); emulator, BIOS, mkpsxiso, armips and xdelta3 in `tools/`; `emu.py --selfcheck` passes on the original disc and the emulator window takes keyboard input. `tools/routes/boot.txt` skips the opening movie and ends on the title screen. Disc unpack + repack is byte-identical on both tracks (`tests/test_disc.py`).
- **Next:** finish phase 1. `docs/re/disc.md` has a head start: archive decoded (`tools/archive.py`), pictures decoded (`tools/tim.py`), font found. Left:
  - prove the `.MSG` text codes against a string seen in game, and list control codes and free space;
  - graphics-text survey in `docs/re/graphics.md` (most text here is pictures);
  - find where the EXE draws text and picks files, and whether it hardcodes sectors or sizes;
  - spoken lines in the movies and XA audio; earlier patches and official English names.
- **Emulator slots:** the 8 machine-wide slots were full for up to 35 minutes at a time; queue runs in the background and do static work meanwhile.
- **Phase 3 note:** the disc half already passes; what's left there is writing `PSY2.D` back from its files.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
