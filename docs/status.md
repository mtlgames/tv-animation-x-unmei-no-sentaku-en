# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Phase 0 (setup) done 2026-12-30. The build packs the disc unpatched so far.
- **Done:** repo wired (hook, `rom.sha1`, `build.py`, `tools/check.py`); PCSX-Redux QA fork, SCPH-5500 BIOS, mkpsxiso, armips and xdelta3 in `tools/`. Disc unpack + repack is byte-identical on both tracks (`tests/test_disc.py`).
- **Next:** phase 1. Disc contents: `SLPS_034.59` (985,088 B, the EXE), `PSY2.D` (134,189,056 B, the only data archive: header, compression and text unknown), `STR/OP.STR`, `STR/ED_1.STR`, `STR/ED_2.STR` (movies), `XA/*.XA` (music and voices). Then `docs/re/` notes and the graphics-text survey.
- **Phase 3 note:** the disc half already passes; what's left there is unpack + repack of `PSY2.D` once its format is known.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
