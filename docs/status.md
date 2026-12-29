# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 0. Setup: all wired, two emulator runs still to pass (see Next). The build packs the disc unpatched so far.
- **Done:** repo wired (hook, `rom.sha1`, `build.py`, `tools/check.py`); PCSX-Redux QA fork, SCPH-5500 BIOS, mkpsxiso, armips and xdelta3 in `tools/`. The guard hook blocks the in-session canary. The emulator window takes keyboard input (Start: movie, title, game). `doctor.py . --guard` passes without the smoke. Disc unpack + repack is byte-identical on both tracks (`tests/test_disc.py`).
- **Next:** on 2026-12-30 the machine's 8 emulator slots were full of other projects' runs, so these were still queued. Run both, then set phase 0's `passes`:
  1. `python -X utf8 tools/skill.py emu.py "rom/TV Animation X - Unmei no Sentaku (Japan).cue" --out work/qa/setup --selfcheck`
  2. phase 0's `check` in `docs/status.json`
- **Then phase 1:** a head start is in `docs/re/disc.md`: archive decoded (`tools/archive.py`), pictures decoded (`tools/tim.py`), font found. Left: prove the `.MSG` text codes, survey all graphics text, find where the EXE draws text, movies and voices, earlier patches.
- **Phase 3 note:** the disc half already passes; what's left there is writing `PSY2.D` back from its files.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
