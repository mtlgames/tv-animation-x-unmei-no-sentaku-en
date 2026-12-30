# Text engines, encoding, pointers, and fonts

All findings below are **verified** by MIPS disassembly and decoded-glyph rendering unless marked **guess**.

## Overview
There are **4 text sources** in the game (besides bitmap TIM graphics in `docs/re/graphics.md`):
1. **`0_C.MSG`** — 64 character special-move names (Character Select / Command display, drawn by `1_PFS.B`).
2. **`2_T.MSG`** — 24 tutorial instruction strings (Introduction / Tutorial mode, drawn by `1_PFM.B`).
3. **`1_PFS.B` Staff Roll table** — 415 credit lines (312 non-empty) drawn with `0_SR00.D`'s 6 font TIMs.
4. **`1_PFS.B` Memory Card Save Title** — 1 Shift-JIS string (`+0x7A0`, RAM `0x8009CCC0`).

**Verified absent:**
- Zero PS1 BIOS kanji font calls (`Krom2RawAdd`, `B0:51h`/`B0:53h`) in `SLPS_034.59`. **verified** (instruction scan).
- Zero Shift-JIS text in `SLPS_034.59`, `1_PFM.B`, `1_PFR.B`, `1_P*_*.B`, `1_WLD*.B`, `*.PRM`, `*.DAT`, `*.H`, `*.M`, `*.MT`, `*.HD`. **verified** (full archive scan).
- `0_FONT.TIM` (16×16 older font, missing 11 glyphs at the end) and `2_FONT.TIM` (exact pixel/CLUT duplicate of `0_CS00.D` TIM#55 at VRAM `896,256`) are **never loaded by any code** in the EXE or overlays. **verified** (case-insensitive string scan across EXE and all 791 archive files).

---

## Extracted script

Run `python -X utf8 tools/extract.py check` to verify the original tracks against `rom.sha1`, unpack to a temporary directory, and check all 504 records against `script/*.json`. The check follows every pointer in order, validates each start against the previous encoded end plus required alignment, and compares the regenerated pools, terminators and padding byte for byte. It rejects unknown glyphs and checks the source fields in committed order. The test suite also checks known readings. Byte identity cannot by itself distinguish visually similar characters or detect text outside these four ranges.

`python -X utf8 tools/extract.py dump [--lang en]` prints a JSON object keyed by script filename stem. It leaves translated files untouched. Each file holds the corresponding array. IDs use the viewer's zero-based hexadecimal index, including the blank credit lines. `ptr` is the pointer slot's file offset (null for the fixed title), `offset` the string's file offset, and `bytes` the original length through the terminator, excluding alignment. Keep these fields, `id`, `box` and `jp` unchanged. The other fields can change during translation. `max` awaits in-game measurements except for the title's in-place byte budget.

| File | IDs | Source range, end exclusive | Bytes through terminators | Remaining bytes |
|---|---|---|---:|---|
| `c_msg.json` | C:0000–003F | `0_C.MSG` 0x82–0x3B6 | 820 | 130-byte count and offsets before, 1,098 zeros after |
| `t_msg.json` | T:0000–0017 | `2_T.MSG` 0x32–0x1CC | 410 | 50-byte count and offsets before, 1,588 zeros after |
| `staff.json` | S:0000–019E | `1_PFS.B` 0x26ADC–0x291C0 | 9,404 | 552 bytes of zero alignment within the range |
| `save_title.json` | M:0000 | `1_PFS.B` 0x7A0–0x7D4 | 51 | 1 zero pad byte |

`tbl/*.tbl` list only referenced cells as little-endian byte pairs. `tools/tbl.py` consumes `{end}` on decode and the extractor omits it from JSON. Preserve the credit column control `{tab}`, even the trailing one on S:0044. Fullwidth Latin letters and spaces are large glyphs. ASCII letters and spaces use the small font. Keep the 103 `spacer` rows in order. Identical tutorial fragments retain independent IDs because their button contexts differ. The separate gallery command-list images include additional moves and conditions (see [graphics.md](graphics.md)).

## English renderer and marker gate (Phase 5)

The original formats below still apply to extraction. For insertion use `tools/english.py`, `tools/latin.py` and `tools/asm/english.asm`. The build runs armips with warnings treated as errors. No new RAM, archive sectors or relocated tables are needed. The measurements in [boxes.tsv](../boxes.tsv) supersede the proposed strategies below.

- Use printable ASCII in `en`, one line per ID. Keep every staff `{tab}` including S:0044's second, trailing tab. Leave all 103 spacers empty. `english.groups(row)` gives the box for each visible column, `english.LIMIT` counts letters and `english.columns(row)` validates the result. Both Direct Key placements use the same 24-letter limit. The original staff copyright glyph needs an ASCII alternative such as (C) or a new cell at translation time.
- C and T retain their u16 counts and relative offsets. The body now stores one byte per printable character, ASCII minus 32, and FF ends the line. The draw loop uses byte loads and keeps the 24-bit GPU ordering table mask. C uses 9×18 cells at 28 per row. T uses 6×16 cells at 42 per row. Each source row appears twice vertically so either interlaced field carries every stroke. T:0008–000D and T:0010–0017 include adjusted positions to clear the icon banners and fit inside the x474 rule. A fixed pitch fits all markers without a separate VWF table.
- Staff uses byte indices, FE tab and FF end. Values 0–94 select individual letters (12px). Values 95–253 select frequent pairs (24px). The build counts non-overlapping pairs separately per column, draws their bitmaps into 24px cells on the first three pages and falls back to singles for uncommon pairs. The drawer uses the left half for singles. Pointers are still absolute u32, but lines no longer need alignment. Check the packed size as well as individual widths. A new translation can change which pairs are encoded.
- M uses ASCII input mapped to fullwidth Shift-JIS, up to 25 characters. The game writes the title into a fresh card. The gate checks the title and save checksums through `debug.save.read_save` and boots the card in the Japanese BIOS with no disc. The BIOS field is wider than the source allocation. Keep the 50-byte in-place cap and the unchanged filename.

`python -X utf8 tools/markers.py check` builds separate marker and glyph discs, runs cold boots and checks the logged IDs plus expected foreground pixels for all nonempty C/T/S rows. The Direct Key header is sampled at C:0000. `LESSONS=1` reuses the menu draw site for the topic prompt and the actual lesson renderer, including all 13 switch cases and both states of the charge lesson. It does not simulate every input sequence. The two-column and single-column staff layouts are paged through the real drawer. A separate cold boot exercises the normal rolling credits. The BIOS check samples the title edges and checks the full saved string. Proofs are local under `work/qa/{markers,glyphs}/`.

`python -X utf8 tools/markers.py verify` rechecks existing captures. `python -X utf8 tools/markers.py english` exports the actual translated rows and runs the same width gate against those measurements. `python -X utf8 build.py --english` requires populated translations. Normal builds currently use markers. The width gate covers extracted rows, not bitmap labels, subtitles, or other undiscovered text.

## 1. Shared `.MSG` engine (`0_C.MSG` and `2_T.MSG`)

### Binary format (identical for `0_C.MSG` and `2_T.MSG`)
- Offset `0x0000`: `u16 count` (`0x0040` = 64 in `0_C.MSG`; `0x0018` = 24 in `2_T.MSG`).
- Offset `0x0002`: `u16 offsets[count]` — byte offsets **relative to file offset `0x0002`** (`ptr = data + 2 + offsets[id]`).
- String body at `data + 2 + offsets[id]`: sequence of `u16` glyph cell indices terminated by **`0xFFFF`**.
- **Control codes:** **None.** Every `u16 != 0xFFFF` is drawn directly as a font cell index (`row = code / cols`, `col = code % cols`). **verified** (disassembly of `0x80019E64` and rendering all 64 + 24 strings).

### Code in `SLPS_034.59`
- **`msg_init(void *msg_buf)` at `0x80019E48`:**
  - `*(u16*)0x800233F0 = *(u16*)msg_buf` (string count).
  - `*(void**)0x800233F4 = msg_buf + 2` (offset table base).
  - Called from exactly 2 sites: `1_PFS.B` `0x800A15CC` (for `0_C.MSG`) and `1_PFM.B` `0x800E13CC` (for `2_T.MSG`). **verified** (xref).
- **Font descriptor struct at `0x800203F0`:**
  - `+0x00`: `u16 cell_w` (glyph width AND x-advance in pixels)
  - `+0x02`: `u16 cell_h` (glyph height in pixels)
  - `+0x04`: `u16 tpage` (PS1 GPU texture page)
  - `+0x06`: `u16 clut` (PS1 GPU CLUT ID)
  - `+0x09..+0x0B`: `u8 r, g, b` (SPRT vertex tint, neutral `0x80`)
- **`msg_draw(ot, prim_buf, x, y, string_id)` at `0x80019E64..0x8001A0D4`:**
  - Bounds-checks `string_id < *(u16*)0x800233F0`.
  - Computes `cols = 256 / cell_w`.
  - Loops `code = *(u16*)ptr` until `0xFFFF`:
    - `row = code / cols`, `col = code % cols`, `u = col * cell_w`, `v = row * cell_h`.
    - Emits a `0x14`-byte `SPRT` packet (`SetSprt` at `0x8005BD44`) at `(x, y)` with `(u, v, cell_w, cell_h, clut, r, g, b)`.
    - Advances `x += cell_w` (`0x8001A03C`).
  - Appends a `0x0C`-byte `DR_TPAGE` packet (`0xE1000200 | (tpage & 0x9FF)`).
  - Called from: `1_PFS.B` `0x800B103C`, `0x800B1138`, `0x800B11F0` (Character Select move lists) and `1_PFM.B` `0x800E2050` (Tutorial text). **verified** (disassembly + xref).

### `0_C.MSG` details
- **File size:** 2,048 B (1 sector); used bytes `0x000..0x3B6` (950 B); **1,098 B free** in place.
- **Strings:** 64 special move names (`00: なし`, `01: 投げ`, `02: エナジーヒート`, ..., `63: 暗黒拳`), length 1–12 glyphs.
- **Font:** `0_CS00.D` TIM#55 (4bpp, 256×256, VRAM `(960, 256)`, CLUT `(640, 477)` -> `tpage = 0x1F`, `clut = 0x7768`).
- **Grid:** `18×18` px cells, `cols = 256 // 18 = 14`, `14×14 = 196` cells (`0x00..0xC3`).
- **Used glyph range:** 142 distinct codes within `0x00..0xBC` (189 cells, kanji + katakana + minimal hiragana, **no Latin letters**). `0xBC` is a space. Cells `0xBD..0xC3` (7 cells) are empty.
- **Setup site:** `1_PFS.B` `0x800A15D4..0x800A15F4` writes `cell_w = 18`, `cell_h = 18`, `tpage = 0x1F`, `clut = 0x7768`.
- **Phase 5 English strategy:** Replace `0_CS00.D` TIM#55 glyphs with an English proportional/half-width font (e.g. 9×18 or 8×18 / VWF width table) and hook `msg_draw` (`0x80019E64`) to advance `x` by each glyph's width (and use narrower `SPRT` width) so full English move names fit comfortably without abbreviation.

### `2_T.MSG` details
- **File size:** 2,048 B (1 sector); used bytes `0x000..0x1CC` (460 B); **1,588 B free** in place.
- **Strings:** 24 tutorial lines (`00: メニューを選んでください`, ..., `23: を連打します`), length 2–16 glyphs. Note that lines `02..09`, `14..23` are fragments placed adjacent to PS1 button-icon sprites drawn from `2_TEACH.D` (`1_PFM.B` callers of `0x800E2010` pass explicit `(x, y)` coordinates).
- **Font:** `2_TEACH.D` TIM#51 (4bpp, 256×256, VRAM `(832, 0)`, CLUT `(816, 255)` -> `tpage = 0x0D`, `clut = 0x3FF3`).
- **Grid:** `12×12` px cells, `cols = 256 // 12 = 21`, `21×21 = 441` cells (`0x000..0x1B8`).
- **Used glyph range:** `0x025..0x151` (82 unique codes). **Already contains `0-9` and uppercase `A-Z`** at the top left (rows 0–2, cols 0–15), hiragana/katakana below, kanji + `□○△×` in cols 16–20.
- **Setup site:** `1_PFM.B` `0x800E13D4..0x800E1404` writes `cell_w = 12`, `cell_h = 12`, `tpage = 0x0D`, `clut = 0x3FF3`, `rgb = 0x80`.
- **Phase 5 English strategy:** Add lowercase `a-z` + punctuation to `2_TEACH.D` TIM#51 (plenty of empty/freed JP cells!) and share the VWF/narrow-advance hook in `msg_draw` (`0x80019E64`) so English tutorial explanations fit cleanly alongside the button icons.

---

## 2. Staff Roll (Credits) engine (`1_PFS.B` + `0_SR00.D`)

- **Loader & controller:** `1_PFS.B` `0x800A62DC..0x800A6708` loads `@0:sr00.d` (6 font TIMs) and `@0:sr0%x.d` (sepia character stills).
- **Line drawer:** `1_PFS.B` `0x800B5908..0x800B5CA0`.
- **Pointer table:** `0x800C56E0` (file offset `0x291C0` in `1_PFS.B`), **415 (`0x19F`) `u32` pointers** into the string pool at **`0x800C2FFC..0x800C56DE`** (file `0x26ADC..0x291BE`, 9,954 bytes).
  - Each of the 415 pointers targets a separate four-byte-aligned line. 275 lines have two zero bytes before the next line, and the last line has two zero bytes before the pointer table. The table ends at file offset `0x2983C` exclusive. No other aligned u32 in this overlay points into the pool.
  - The counts describe fonts. There are 103 empty lines, 200 large-only lines (including fullwidth Latin), 96 mixed lines (including large indents) and 16 small-only lines.
  - Cast/staff entries alternate an uppercase romaji/English line (e.g. `KAMUI SHIROU <tab> KENICHI SUZUMURA`) with a kanji line (`司狼 神威 <tab> 鈴村 健一`), followed by Japanese production roles/company credits.
- **Encoding:** signed 16-bit (`s16`) stream per line:
  - **`-1` (`0xFFFF`)**: end of line.
  - **`-2` (`0xFFFE`)**: column tab — sets `x = 0` (lines start at `x = -300` = `-0x12C` relative to screen center; 2-column role / name layout).
  - **`0..999`**: 24×24 large glyph from `0_SR00.D` (10×10 cells per page, `page = code // 100`, `row = (code % 100) // 10`, `col = code % 10`, VRAM X = `640 + page*64`, CLUT `0x3C28 + (page << 6)`). VRAM pages 0–5 correspond to TIM indices **1, 2, 4, 5, 3, 0** in file order, verified with `tools/tim.py`. The last page shares space with the small fonts. Large uppercase letters are at codes 190–215 and digits at 220–229.
  - **`1000..1999`**: 14×14 small ASCII glyph in `0_SR00.D` TIM#00 bottom area (`v = 0xC0 + row*14`, `u = col*14`, 17 cols/row, `y_offset = +24`, `tpage = 0x4F`, `clut = 0x3D68`). Codes `1000..1025` = `A..Z`, `1033` = space.
  - **`>= 2000`**: 14×20 small digits in `0_SR00.D` TIM#00 (`v = 0xDC`, `u = (code - 2000)*14`, `y_offset = +4`).
- **Phase 6/7 English strategy (D3: Credits in English):** Translate all Japanese credit lines into English using the existing 24×24 and 14×14 Latin glyphs in `0_SR00.D` (and add lowercase or punctuation if desired), repacking into the 9,954-byte pool inside `1_PFS.B`.

---

## 3. Memory Card Save Title (`1_PFS.B`)

- **Save filename:** `BISLPS-03459` at `1_PFS.B` `+0x7EC` (RAM `0x8009CD0C`) — **DO NOT MODIFY** (must match disc product code).
- **Save title (Shift-JIS):** `1_PFS.B` `+0x7A0` (RAM `0x8009CCC0`):
  - Original: `Ｘ　ＴＶ　ａｎｉｍａｔｉｏｎ　エックス　運命の選択` (50 bytes Shift-JIS + NUL at `+0x7D2`, then one zero). The next string `mcard_w` starts at `+0x7D4`. Keep the encoded title within 50 bytes in place.
  - PS1 Memory Card header title field accepts up to 64 bytes of Shift-JIS (e.g. fullwidth `Ｘ：　Ｕｎｍｅｉ　ｎｏ　Ｓｅｎｔａｋｕ` or `Ｘ：　Ｔｈｅ　Ｓｅｌｅｃｔｉｏｎ　ｏｆ　ｔｈｅ　Ｄｅｓｔｉｎｙ` — check exact byte length & copy size in `1_PFS.B` before editing).
- **Save icon:** `0_ICON.D` (3 animated 16×16 4bpp TIMs of the red `X` logo; no Japanese text).
