# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `setup.md`: `setup_repo.py --rom X.cue` hashes only the cue; list the track .bin files in `rom.sha1` by hand, or a wrong dump passes.
- `setup.md`: PCSX-Redux's window ignores a tap from `orca computer press-key` (too short). WM_KEYDOWN, 400 ms, WM_KEYUP posted to the window registers, without focus.
- `platform-ps1.md`: some TIMs carry VRAM coordinates past 512 lines (y 316, height 480) that the game overrides: validate a TIM by its block sizes, not its VRAM bounds.
