# Disc and archive

## Disc
- `SLPS_034.59` (EXE): loads at 0x80010000 after a 0x800 header, entry 0x80056878. **verified** (header).
- `PSY2.D`: every game file except movies and XA audio.
- `STR/OP.STR`, `ED_1.STR`, `ED_2.STR`: movies. `XA/*.XA`: BGM and voice sets. Track 2 is a dummy audio track.
- dumpsxiso + mkpsxiso 2.30 rebuild both tracks byte-identical. **verified** (`tests/test_disc.py`).

## PSY2.D
- No header. The table is in the EXE at file offset 0xBF3C: 12-byte records, 9-byte NUL-padded name, u8 directory (0-4), u16 start sector
  (2048-byte sectors). 791 records, then a nameless one whose sector, 0xFFF2, is the archive's length. **verified**: the files cover the
  archive end to end (`tests/test_disc.py`); `tools/archive.py` lists and extracts them.
- Start sectors are u16, so the archive can't grow past 65,535 sectors: 13 more than now. A bigger file needs another's space or a code patch.
- Whether anything else in the EXE hardcodes sectors or sizes: **not checked**.

| Dir | Files | Bytes | Seen in it |
|---|---|---|---|
| 0 | 383 | 98,924,544 | `GP*.D` (270, ~300 KB pictures), `CL`, `CS`, `G`, `GC`, `LD`, `OP`, `SR`, `TT`, `FONT.TIM`, `C.MSG`, `MCMSG.D`, `END.MT`, `FILE.TXT` |
| 1 | 61 | 2,336,768 | `P?_#.B`, `WLD*.B`, `*.XCH` (XA indexes) |
| 2 | 36 | 589,824 | `FONT.TIM`, `T.MSG`, `CNAME.D`, `PMENU.D`, `RESLT.D`, `TEACH.D`, `TEACH.MT`, `*.PRM` |
| 3 | 25 | 2,154,496 | stages `G??.DT/.HD` |
| 4 | 286 | 30,183,424 | characters `P*.D/.M/.MT`, sound banks `*.V` |

`FILE.TXT` (dir 0) is the developers' lower-case file list.

## Text and pictures (first look: **guess** unless marked)
Most text is drawn as pictures: uncompressed TIMs, several back to back in one `.D` file (`tools/tim.py` lists them and writes PNGs).
Every `.D`, `.DT` and `.TIM` file holding a TIM is TIMs plus at most 2,072 other bytes (mostly sector padding), so nothing big hides in them. **verified** (count).
Survey groups by TIM count: `P*.D` 4,476 (character textures), `G??.DT` 468 (stages), `GP*.D` 270, `GC*.D` 286, `G*.D` 199, `LD*.D` 182,
`OP*.D` 138, `BTL.D` 117, `CS*.D` 93, `TEACH.D` 81, `CL*.D` 74, `TT*.D` 73, `SCR.D` 59, `SR*.D` 50, `COM.D` 48, `CFACE.D` 44, `OPTN.D` 40,
`MCMSG.D` 26, `CNAME.D` 22, `ASAVE.D` 19, `RESLT.D` 12, `OB*.TIM` 12, `E*.TIM` 11, `JYU*.D` 10, `PMENU.D` 7, and single ones.
- `FONT.TIM` (one in dir 0, one in dir 2, not identical): 4bpp 256x256, 16x16 cells. The dir 0 one holds move-name kanji, then katakana
  from cell 0x60 (ァ), last glyph ヴ at 0xB1. No Latin letters; cells from 0xB2 on are empty. **verified** (rendered).
- `C.MSG`, `T.MSG`: u16 byte-offset table, then strings of u16 codes ending in 0xFFFF; probably code = font cell, i.e. move names.
- `MCMSG.D`: the memory-card messages, one TIM each. **verified** (rendered).
- `CNAME.D`: 56x12 TIMs, probably character names. `TEACH.D`: tutorial pieces. `OP*.D`, `G0*.D`, `CL*.D`, `TT*.D`: small TIMs, not viewed.
- `GP*.D`: one 640x480 8bpp picture each, mostly gallery stills. `GP001.D`-style pages include per-character move lists in Japanese with the
  name also in the game's own romaji ("Kamui Shirou"). 24 of the 270 viewed: the rest need a look in the survey.
- No Shift-JIS kana strings in the EXE.
- `END.MT`, `TEACH.MT` start with a different header (u16 1, u16 3, u32 offsets) and look like motion data, not text.
- Not looked for yet: spoken story lines without on-screen text (XA voices, movies).
