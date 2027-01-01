# Movies, XA audio, and prior-work research

All findings below are **verified** against the disc in `rom.sha1` (`work/disc-identity/tree/`) unless marked **guess**.

## Prior patches and tools
- **No prior English fan translation, partial patch, or game-specific romhacking tool exists** for *TV Animation X: Unmei no Sentaku* (`SLPS-03459`). **verified** (web search).
- **Official English names:** CLAMP's *X* TV anime (Geneon/Pioneer/Funimation) and Viz manga establish standard English spellings for every character and faction (recorded in `glossary.md` per D1/D2).

## Movies (`STR/*.STR`)
- Extracted by `dumpsxiso` as 2336-byte Mode 2 sectors (`str2352.py` converts to 2352-byte for `ffmpeg -f psxstr`).
- Movie descriptor table in `SLPS_034.59` at **`0x8002824C`** (file `0x18A4C`, 20-byte records: `char *path, u32 mode, u32 end_frame, u32 unk, u16 w, u16 h`), read by the player at **`0x80026894..0x80026B50`**:

| # | File | Sectors (2336 B) | Size | Format | End frame / Dur | Spoken content & visual text |
|---|---|---:|---:|---|---|---|
| 0 | `\STR\OP.STR;1` | 13,190 | 30.8 MB | MDEC 320×240 15fps + XA 37.8 kHz stereo | `0x521` (1,313 f / 87.9 s) | TV anime OP theme song (*eX dream* by Myuji). **No spoken dialogue, no burned-in text.** |
| 1 | `\STR\ED_1.STR;1` | 19,264 | 45.0 MB | MDEC 320×240 15fps + XA 37.8 kHz stereo | `0x780` (1,920 f / 128.4 s) | **Dragons of Heaven Ending — VOICED STORY CUTSCENE** (~15 spoken lines: Yuzuriha & Kusanagi at the plaza, Fuma's promise under the tree, Kotori & Fuma). No burned-in text. **Needs English subtitles.** |
| 2 | `\STR\ED_2.STR;1` | 20,860 | 48.7 MB | MDEC 320×240 15fps + XA 37.8 kHz stereo | `0x820` (2,080 f / 139.0 s) | **Dragons of Earth Ending — VOICED STORY CUTSCENE** (~10 spoken lines: Kanoe/narration over burning Tokyo, Kamui vs Fuma final exchange, Fuma's promise under the tree, a last "thank you" from Kamui or Fuma). No burned-in text. **Needs English subtitles.** |
| 3 | `\STR\ED_3.STR;1` | — | — | (unused entry in EXE table) | `0x820` | Not present on disc. |

- **Subtitle script:** `script/fmv.tsv` (`F:1` = `ED_1`, `F:2` = `ED_2`; start and end in seconds of the movie). Transcribed with faster-whisper large-v3; speakers named from the frame at each line, off-screen ones from voice pitch. Unsure: `F:1:04`, where パフェ is the best fit for a mumbled word; the narrator of `F:2:01`; whether Fuma or Kamui says `F:2:09` (speaker `?` in the sheet: the figure has its back turned, and music masks the pitch, median 176 Hz against 107-182 Hz for both men's other lines).
- **Subtitle strategy (Phase 7):** Per `SKILL.md` ("Voiced FMVs get English subtitles: plain outlined text, no background box, each line in its speaker's voice") and `platform-ps1.md` (`patchaudit.py` fails patches carrying >16 MB of re-encoded original movie footage), **draw subtitles at runtime** from a hook in the movie player (`0x80026894..0x80026B50`) rather than re-encoding `ED_1.STR` / `ED_2.STR` (93.7 MB combined).

### Subtitle hook (built, `tools/asm/subs.asm` + `tools/subs.py`)
- Player `0x80026D48`; frames 15 fps. `strNext` (`0x80027438`) reads the STR header frame number at `0x80027484` with `s1` = movie record. The `DecDCTout` callback (`0x8002726C`) uploads each decoded slice with `LoadImage` at `0x80027380` (16 px wide, 240 rows, RGB888). **verified**.
- Hooks on both composite white text with a 2 px dark outline into the slice. 24-bit framebuffer, so no sprites. Cues are matched by movie record and frame.
- Payload (code + cues + text + font) is appended to `1_PFS.B` (4 KB at its original end, `0x800CA520`). The EXE's overlay init table (`0x8001B724`, entry 0) points at a stub there, which copies it to `0x801FC800` (never written in battle, title, endings, staff roll, gallery, tutorial, result), zeroes the source and jumps to the original init `0x8009D70C`. The EXE's own zero runs are load buffers. **verified**.
- `tools/debug/subs_shots.lua` (after `warp.lua`) shoots every cue.

## XA Audio (`XA/*.XA` + `1_*.XCH`)
- Master table in `SLPS_034.59` at **`0x8001E794`** (8 `XA` path pointers) and **`0x8001E7B4`** (8 `.XCH` name pointers).
- Each `.XCH` in `PSY2.D` dir 1 holds `u32 count` followed by `count` × 12-byte records `(u32 start_sector, u32 end_sector, u32 channel_id)` (18.9 kHz stereo 4-bit XA-ADPCM, `ci = 0x05`, subheader `file = 1`, `ch = channel_id & 0xF`). **verified** (decoded samples with pure-Python XA decoder + `faster-whisper`).
- Unused leftover `.XCH` files in dir 1 (not in the EXE table): `1_AA.XCH` (12), `1_VOI.XCH` (43), `1_VOI2.XCH` (156).

| Idx | XA File | XCH File | Clips | Size | Content (verified by sample decoding) |
|---:|---|---|---:|---:|---|
| 0 | `BGM.XA` | `BGM.XCH` | 17 | 65.0 MB | Background music tracks (~86 s avg) |
| 1 | `VT1.XA` | `VT1.XCH` | 43 | 4.5 MB | Unused early takes of the tutorial narration (Seiichiro Aoki). The game plays `4_TC0NN.V` instead: see below |
| 2 | `VWIN.XA` | `VWIN.XCH` | 156 | 9.9 MB | Post-battle victory/taunt lines (11 fighters, ~1.5–4.9 s each; no on-screen text box in original) |
| 3 | `VT2.XA` | `VT2.XCH` | 43 | 4.3 MB | Unused early takes of the tutorial narration (Satsuki Yatoji). The game plays `4_TC1NN.V` instead |
| 4 | `VSYS.XA` | `VSYS.XCH` | 62 | 3.3 MB | Short system/menu/character-select voice calls (~0.6–1.1 s) |
| 5 | `VCLR.XA` | `VCLR.XCH` | 15 | 1.7 MB | Battle-mode Clear screen voice lines (~2.4–3.7 s, played over `0_CL00.D`/`0_CL01.D` seal animation; e.g. *"封印は無事守りました"*, *"これで封印は一つ壊れたようだな"*) |
| 6 | `VEND.XA` | `VEND.XCH` | 22 | 4.1 MB | Character ending voice lines (11 fighters × 2 clips, ~1.5–2.1 s, played over `0_E10..E1A.TIM` ending stills; e.g. *"余計な真似を"*, *"天の龍は滅びた"*) |
| 7 | `VGYA.XA` | `VGYA.XCH` | 57 | 3.7 MB | Gallery voice clips (character sound test) |

## Tutorial speech (`4_TCgNN.V`) and its subtitles (`tools/asm/voices.asm` + `tools/subs.py`)
- The tutorial makes no XA request. Each lesson loads a VAB, `TC%03d` (`0x80024130`; guide 0 = Seiichiro, 1 = Satsuki; bank 00 introduction, 01..13 lessons), 43 samples a guide, one per program. **verified** (call trace, `tools/voices.py`).
- Speech is effects 100..104 (programs 0..4) through `0x80025274`, which always keys SPU voice 1 (`0x8002534C`, `SsUtKeyOnV`). The normal effect player `0x800250F8` skips voice 1. **verified** (disassembly, call trace).
- The played takes differ from the XA ones in the instructions: Retreat Barrier is the Barrier Guard button (XA: Guard), grabs are Strong + Light Attack (XA: Guard + Light Attack), and only Psychic Impulse names a cost (25%). `script/voices.tsv` follows the played samples (faster-whisper large-v3, two passes).
- Renderer: the key-on hook notes the program; the end of every tutorial frame (`0x800DC24C`) draws the line with the game's `msg_draw` while voice 1's envelope (`0x1F801C1C`) is not zero, so there is no timing table and a skipped line vanishes with its voice. White pass plus four black diagonal passes for the outline.
- The code and lines are in `2_T.MSG` (grown from 2 KB to 8 KB, on the heap); the stubs and state bytes use `msg_draw`'s dead divide checks (`0x80019EFC..0x80019F17`, `0x80019F48..0x80019F57`).
- `tools/debug/voice_log.lua` shoots every line and logs the packet buffer's peak (`0xA220` of `0xB400` in a full run). A run with no buttons pressed plays 38 of a guide's 43 lines; programs 1..4 of bank 00 (the button hints) and program 4 of bank 13 (default settings) never key on. Speech is motion command `0x11` + program (handler `0x80012F14`), and `2_TEACH.MT` holds exactly those 38 (`0xCE4`..`0x18B8`), so the five are dead data. **verified** (both guides' full runs, file scan). They are translated all the same, and left out of the coverage list (`subs.UNPLAYED`).

- **Note on unsubtitled XA voices:** Unlike the two full story FMVs (`ED_1.STR`, `ED_2.STR`), `VCLR.XA` (15 clips), `VEND.XA` (22 clips), `VWIN.XA` (156 clips), `VSYS.XA` (62), and `VGYA.XA` (57) are standard fighting-game Japanese voice clips without native subtitle boxes; only `ED_1.STR` and `ED_2.STR` are required under the skill's Voiced FMV rule (optional runtime subtitles for `VEND.XA`/`VCLR.XA` can be considered later if desired, without altering XA audio).
