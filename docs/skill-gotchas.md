# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `platform-ps1.md` — SLPS-03459's tutorial can leave alternating scanlines black even in successive captures. Doubling every Latin bitmap row preserves the glyphs in either field.
- `emulator-qa.md` — For a BIOS memory card tour PCSX-Redux needs explicit `-no-fastboot` as well as omitting `-loadiso` when portable settings have FastBoot enabled. See `tools/debug/card.py`.

- `platform-ps1.md` — Sort staff font pages by VRAM X before mapping cells. SLPS-03459 loads TIMs 1, 2, 4, 5, 3, 0 in page order and shares the last page with two smaller fonts.
- `setup.md`: `setup_repo.py --rom X.cue` hashes only the cue; list the track .bin files in `rom.sha1` by hand, or a wrong dump passes.
- `setup.md`: PCSX-Redux's window ignores a tap from `orca computer press-key` (too short). WM_KEYDOWN, 400 ms, WM_KEYUP posted to the window registers, without focus.
- `platform-ps1.md`: some TIMs carry VRAM coordinates past 512 lines (y 316, height 480) that the game overrides: validate a TIM by its block sizes, not its VRAM bounds.
- `platform-ps1.md` — Check the records after the last named archive member. In SLPS-03459 the end sector belongs to a blank directory-4 record and the following 0xFF terminator holds zero.
- `platform-ps1.md`: `faster_whisper.WhisperModel.transcribe(wav_path)` fails with `TypeError: av.open() got an unexpected keyword argument 'metadata_errors'` on older PyAV; load the WAV with `wave` + `numpy` as a 16 kHz `float32` array and pass the array directly.
- `translation.md` §Story pass: `qa_gate.py check` compares the manifest with the saved chapter files only, so a script edited after the review still passes. Regenerate the chapters into a temp dir in `batches.py lint` and compare those hashes with the manifest.
- `graphics.md`: a redraw tool that checks "every row in the TSV was drawn" passes when a row is deleted. Keep an id inventory taken from the survey and compare against that.
- `platform-ps1.md`: a zero run in the EXE with no static `lui` refs can still be a load buffer. Watch it on the original disc across scenes before putting code there.
- `platform-ps1.md`: with no free RAM in the EXE, append to the overlay that needs the code and copy it under the stack from the overlay's init (page-watch to prove it is never written).
- `emulator-qa.md` §Debug tool: the warp into battle skips the frontend's setup and is timing-flaky on the untouched disc too (stuck on a VRAM-garbage screen, untextured fighters); 2 extra sectors on the disc flips it. Prove battle bugs with a button route on both discs: `2100 -;4 start;240 -;4 down;30 -;` then `4 circle;240 -` five times.
- `platform-ps1.md`: runtime subtitles on a 24-bit STR: composite into the decoded slice right before the player's `LoadImage`.
- `emu.py`: a `.cue` whose `.bin` is missing boots black and exits 0; `--script` lines are silently absent. Check the image exists before trusting a run.
- `emulator-qa.md` §Debug tool: invoking a 240p tutorial overlay from `viewer.lua` while paused in a 480i menu shifts button-pill Y relative to text; moving text to clear the viewer's pill overlapped live 240p gameplay pills until live agent playtesting caught it. Always check live layouts on the original disc before shifting coordinates.
- `platform-ps1.md`: `mkpsxiso` packs multi-track PS1 discs into one combined `.bin`; split Track 1 (`build/x_en.bin`) and unchanged Track 2 (`build/x_en_track2.bin`) with a Redump-style 2-FILE `.cue` in `build.py` so `xdelta3` patches Track 1 only and `patchaudit.py` never flags Track 2 audio as carried data.
- `translation.md` §Voiced FMV: prove which audio the game plays (trace the key-on and CD requests) before transcribing. An XA bank with the right lines can be unused early takes with different instructions; the tutorial here played VAB samples.
- `platform-ps1.md`: subtitles for SPU speech on a fixed voice need no timing table: show the line while that voice's envelope register (`0x1F801C0C + 16 * voice`) is not zero.
- `platform-ps1.md`: armips names ignore case (an `-equ CODE` breaks a `code:` label), and `label(reg)` parses as a function call: write `lo(label)(reg)` or `(a - b)(reg)`.
