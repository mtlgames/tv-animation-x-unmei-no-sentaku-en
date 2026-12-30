# Disc, archive, EXE, and overlays

All findings below are **verified** against the dump in `rom.sha1` (`work/disc-identity/tree/`) unless marked **guess**.

## Disc layout
- `SYSTEM.CNF`: boots `cdrom:\SLPS_034.59;1`. **verified**.
- `SLPS_034.59` (EXE, 985,088 bytes = `0xF0800`): PS-X EXE, loads at `0x80010000` (`0xF0000` bytes -> `0x80100000`) after a `0x800` header; entry `pc0 = 0x80056878`, stack `0x801FFFF0`. **verified** (header).
- `PSY2.D` (134,189,056 bytes = `65,522` sectors of 2048 B): single headerless archive holding all 791 game assets (overlays, TIMs, models, motions, params, text, sound banks, XA indexes). Runs on Taito/Atelier Double's *Psychic Force 2* engine (`PSY2.D`, leftover PF2 character names in unused `1_BTL.D`). **verified**.
- `STR/OP.STR`, `STR/ED_1.STR`, `STR/ED_2.STR`: 2336-byte Mode 2 MDEC+XA movies (note: EXE also has string `\STR\ED_3.STR;1` which is not on disc). **verified**.
- `XA/BGM.XA`, `VCLR.XA`, `VEND.XA`, `VGYA.XA`, `VSYS.XA`, `VT1.XA`, `VT2.XA`, `VWIN.XA`: 2336-byte Mode 2 Form 2 interleaved XA-ADPCM audio banks. **verified**.
- `DUMMY.DA` (Track 2): dummy CD-DA audio track.
- `dumpsxiso` + `mkpsxiso 2.30` rebuild both tracks byte-identical (`tests/test_disc.py`). **verified**.

## `PSY2.D` archive table and loader
- **Table location:** `SLPS_034.59` file offset `0xBF3C` (RAM `0x8001B73C`).
  - Each of the 791 records holds `char name[9]` (ASCII, NUL-padded), `u8 dir` (`0..4`) and `u16 start_sector` (little-endian, 2048-byte sectors into `PSY2.D`).
  - The blank record at `0xE450` has `dir = 4` and `start_sector = 0xFFF2` (65,522 sectors). This sets the end of `4_TITLE.V`. A separate blank record at `0xE45C` has `dir = 0xFF` and sector zero, terminating the directory. **verified** against the EXE bytes.
- **Rebuild** (`tools/archive.py`, `tests/test_disc.py`). Both build modes unpack the members to `work/disc-<name>/assets/NNNN_<dir>_<name>`. Edit members there during the build, preserving any original padding needed for roundtrips. The packer follows EXE order, pads partial sectors with zeros and writes only the sector fields through `0xE45A`. It rejects empty members and totals above 65,535 sectors. Check runtime buffer sizes separately before expanding an asset. Compressed model files pass through as stored.
  - Original `PSY2.D` SHA-1 is `91722f8f84c5d7b6439721ae83efd4454fa78a21`. Original `SLPS_034.59` SHA-1 is `74f35f5be5b79e9003ed02b9bf32f042d1711e31`.
- **Dynamic lookup & sizing (no hardcoded sectors/sizes):**
  - `0x80010BB4` -> `0x80010BD8(0, 0)` scans `0x8001B73C` until `dir == 0xFF` and builds a per-directory index table at `0x800204C8` (count at `0x800204F0`). **verified** (disassembly).
  - Virtual paths use `@<dir>:<name>` (e.g. `@0:mcmsg.d`, `@1:pfs.b`, `@2:t.msg`). `0x80010DD8` parses `<dir>` and `<name>`; `0x80010D74` looks up the record pointer via `0x80010BD8`; `0x80010DA0` computes byte size as `(next_record.start_sector - cur_record.start_sector) << 11`. **verified** (disassembly).
  - `0x80047A40..0x80047C5C` resolves `\PSY2.D;1` dynamically via `CdSearchFile` (`0x800489BC`), adds `record.start_sector` via `CdPosToInt`/`CdIntToPos`, and reads `(next - cur)` sectors. `0x80047C60` returns file size via `0x80010DA0`. Only `0x80047A74` and `0x80047CB4` call the archive lookup/size functions. **verified**: nothing outside `0xBF3C` hardcodes `PSY2.D` sectors or sizes.
- **Archive capacity:** `start_sector` is `u16` (max 65,535), leaving **13 spare sectors** (26,624 B) at the end of `PSY2.D`. Same-size in-place TIM and `.MSG` edits consume 0 extra sectors. If more sectors are ever needed, unused/duplicate files in `PSY2.D` (`0_FONT.TIM` 17 secs, `2_FONT.TIM` 17 secs, `0_FILE.TXT` 2 secs, `1_BTL.D` 22 secs, `1_CFACE.D` 11 secs) total 69+ sectors (141 KB). **verified**.

| Dir | Files | Bytes | Contents |
|---|---|---|---|
| 0 | 383 | 98,924,544 | UI/menu/gallery TIM packs (`GP*`, `GC*`, `G0*`, `CL*`, `CS*`, `LD*`, `OP*`, `OPTN`, `SR*`, `TT*`, `ASAVE`, `MCMSG`, `ICON`, `BAN/TAI/SAKU/E1*/OB*`), `C.MSG`, unused `FONT.TIM`, `END.MT`, `FILE.TXT`, `K0_.KF1` |
| 1 | 61 | 2,336,768 | MIPS code overlays (`PFM.B`, `PFS.B`, `PFR.B`, `P0_1..PF_2.B`, `WLD0..C.B`), XA clip tables (`*.XCH`), unused `BTL.D` & `CFACE.D` |
| 2 | 36 | 589,824 | Battle/tutorial assets (`T.MSG`, `TEACH.D`, `TEACH.MT`, `BTL.D`, `CFACE.D`, `CNAME.D`, `PMENU.D`, `RESLT.D`, `SCR.D`, `WALLN.D`, unused `FONT.TIM`), gameplay params (`*.PRM`), replay demos (`REP*.DAT`), LZSS 3D models (`PM*.H`) |
| 3 | 25 | 2,154,496 | 12 stages (`G00..G0B.DT` TIM textures + `.HD` 3D geometry, plus `WIREW.HD`) |
| 4 | 286 | 30,183,424 | Character 3D models/textures/motions (`P*.M/.D/.MT`), VAB sound banks (`*.V`), battle VFX (`COM.D/.H`, `JYU0/1.D`, `AM7_*.H`) |

## Overlays, RAM map, and free space
- **Overlay loader (`0x800105F0..0x8001064C`):** loads `@1:pf%s.b` (`"S"` -> `1_PFS.B`, `"M"` -> `1_PFM.B`, table at `0x8001B71C`) to the base address stored at `0x800559F0`. **verified** (disassembly).
- **Overlay RAM slots (table at `0x800559F0..0x800559FC`):**
  - `0x8009C520`: Main mode overlay — `1_PFS.B` (188,416 B -> `0x8009C520..0x800CA520`, frontend/menus/gallery/ending/staff roll/memory card) OR `1_PFM.B` (313,344 B -> `0x8009C520..0x800E8D20`, battle/tutorial/results). **verified**.
  - `0x800E8800`: `1_PFR.B` (2,048 B). **verified**.
  - `0x800E9800`: Character overlays `1_P*_1.B` / `1_P*_2.B` (up to 92 KB). **verified**.
  - `0x800FFD00`: Stage overlays `1_WLD*.B`. **verified**.
- **GPU buffers & heap (`0x80010738..0x800107AC`):**
  - `ramsize = 0x00200000` (2 MB, `0x80000000..0x801FFFFF`).
  - Double-buffered GPU packet buffers: `0x80116200` and `0x80121600` (`0xB400` bytes each, ending at `0x8012CA00`).
  - `heep_top = 0x8012CA00`. **verified** (disassembly).
- **Free space and BSS caution:**
  - Almost every large zero run in `SLPS_034.59` is **active BSS or overlay RAM**, NOT free space: `0x8009499C..0x800E8800` (343 KB) is the main overlay area + BSS, `0x800E8800..0x80100000` is secondary overlays, and `0x8001FFF9..0x800559F0` zero runs have hundreds of `lui` references. **verified** (static `lui` xref scan).
  - Similarly, the trailing zeros of `1_PFS.B` (`+0x298D8..+0x2E000`, RAM `0x800C5DF8..0x800CA520`) and `1_PFM.B` (`+0x47570..+0x4C800`) are **overlay BSS** (e.g. `1_PFS.B` stores pointers at `0x800C77C8`, `0x800C77CC`, `0x800C77D0`). **verified** (disassembly).
  - **Free-space candidates.** Phase 5 verified the MSG tails from initialization through viewer completion with `WATCH_MSG=1`. No writes hit physical RAM 0x1C408E–0x1C44D7 (C) or 0x1D392C–0x1D3F5F (T) during the respective marker tours. The watch uses the live pointer passed to `msg_init`. The other candidates below remain unused.
    - `0_C.MSG` has **1,098 B** unused zero tail inside its existing 2048-byte sector (`0x3B6..0x800`). **verified**.
    - `2_T.MSG` has **1,588 B** unused zero tail inside its existing 2048-byte sector (`0x1CC..0x800`). **verified**.
    - **Disproved at runtime (phase 7):** `0x8001E928..0x80020268` is written from early boot (load buffer), and `0x80100000..0x80116200` is scratch in battle and title. Do not use either; see `media.md` for where the subtitle payload lives.
    - `SLPS_034.59` zero runs with 0 static `lui` refs: `0x8001E926..0x8001FFF8` (5,840 B, **guess** — verify not indexed from `0x8001E794` XA table) and `0x80093F98..0x8009419A` (514 B, **guess**). Also `0x80019E64..0x8001A0D4` (`msg_draw`, 624 B) can be rewritten in place for VWF/half-width text.

## Containers and compression
- **`.D` image containers:** All 373 non-character `.D` files (every UI, menu, gallery, clear, loading, staff-roll, tutorial, option, battle, and memory-card pack) are **raw back-to-back uncompressed TIMs starting at offset `0x0000` with zero headers, zero inter-TIM gaps, and zero-padded tails to 2048-byte sector boundaries**. Only the 48 character 3D texture packs (`4_P*.D`) have a `0x20`-byte header and gaps. **verified** (script over all 421 `.D` files).
- **LZSS compression (`lzss0.01`):** Decompressor is in `SLPS_034.59` (`0x80049140` / `0x80049380`, string `$Header: DECLZSS.Cv 1.1 98/01/29 TAGUCHI Exp $` at `0x8003DDEC`). Used **only** on 14 files in `PSY2.D`: `2_PMC0..CA.H`, `2_PMCT.H`, `2_PMGO.H`, `2_PMNM.H` (all 3D Sony HMD models starting with magic `0x00000050` `'P\0\0\0'`). No text or TIM files are compressed. **verified**.

## Built-in Debug Menu (head start for Phase 2)
- `1_PFS.B` contains a complete built-in **`Debug MENU`** routine at **`0x800A0FC0..0x800A10C8`** (`Debug MENU\n\n` string at `0x8009C87C`).
- Mode pointer table at **`0x800C1EC8`** (12 entries, cursor at `0x800C777A`, sub-param at `0x800C777C`):
  `0: BUMPER`, `1: TITLE`, `2: CHAR SELECT`, `3: OPTION`, `4: GALLERY`, `5: MODE SELECT`, `6: RESULT`, `7: ENDING`, `8: STAFF ROLL`, `9: ADJUST`, `10: CLEAR`, `11: BATTLE`. **verified** (disassembly & table dump).
