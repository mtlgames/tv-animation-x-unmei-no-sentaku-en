# Graphics-text survey (Phase 1)

Every TIM-bearing file in `PSY2.D` (all 791 archive entries) was unpacked and audited:
- Every UI/menu/gallery/ending/credits/loading/tutorial/battle TIM pack was rendered to contact sheets (`work/survey/sheets/`) and visually inspected 1:1.
- All 270 `GP*.D` 640×480 gallery stills were scanned with `ocr_jp.py` (`work/survey/ocr_gp.tsv`) and visually verified.
- All 465 unique stage 3D textures (`3_G00..G0B.DT`) were rendered to 4 contact sheets (`work/survey/stage_sheets/`) and visually inspected.
- Every Japanese-bearing TIM was hash-matched across the entire archive to catch duplicate copies in other packs (which caught 32 extra copies in `0_G001.D` and `0_G002.D`, plus duplicates in `0_LDT1.D` and `2_TEACH.D`).

All `.D` UI packs store **uncompressed TIMs back-to-back starting at offset `0x0000` with no header and no gaps** (`docs/re/disc.md`). Replacing any TIM at identical dimensions and bpp requires zero sector growth.

Per **D5**, all graphics text is in scope (titles, menus, banners, cards, move lists).

---

## Summary of Japanese-bearing TIMs (236 live TIMs + 2 unused font copies)

| Group / File(s) | Screen / Context | JP TIM indices | Count | Format / Sizes | Japanese content & notes |
|---|---|---|---:|---|---|
| `0_TT00.D` | Title screen | `#00`, `#03`, `#04` | 3 | 4bpp `256×64`, `256×88` (×2) | `#00`: `© CLAMP・角川書店/TV「X」製作委員会 / ©BANDAI 2002`; `#03` (white glow) & `#04` (red): `TV animation エックス 運命の選択` logo subtitle (`PRESS START button` & `THE SELECTION OF THE DESTINY` already English) |
| `0_TT01.D` | Main menu | `#00`, `#03..#06`, `#12..#16`, `#25..#31` | 17 | 4bpp `72×32`, `84×44`, `156×32`, `180×64` | 5 mode kanji titles (`予兆`, `神威`, `対峙`, `夢見`, `獣`) + 5 blurred shadows (`#12..#16`); 2 guide names (`八頭司颯姫`, `蒼軌征一狼`, `#25..#26`); 5 mode descriptions (`イントロダクション：…`, `バトルモード：…`, `VSモード：…`, `ギャラリー：…`, `オプション：…`, `#27..#31`) |
| `0_ASAVE.D` | Auto-save dialog | `#00..#08`, `#11..#15`, `#17..#18` | 16 | 4bpp `256×24/48/76/128` | All memory-card auto-save prompts/errors (`メモリーカードをチェックしています。`, `セーブしています。`, overwrite confirm, etc.). `#09/#10` (`YES / NO`) and `#16` (`AUTOSAVING`) already English |
| `0_MCMSG.D` | Memory card menu dialog | `#00..#14`, `#17..#23` | 22 | 4bpp `256×24/48/76/128` | Save/load/format/error prompts (largely mirrors `ASAVE.D` plus load messages). `#15/#16` (`YES / NO`), `#24` (`SAVE DATA`), `#25` (`LOAD DATA`) already English |
| `0_CS00.D` | Character & stage select | `#02..#03`, `#13`, `#20..#32`, `#44..#55`, `#57..#61`, `#72` | 34 | 4bpp `92×16`..`256×256` | Factions `#02/#31` (`天の龍`), `#03/#32` (`地の龍`); 11 full kanji fighter names `#20..#30` (shared pixel-for-pixel with `G000..G002#00..#10`); 13 stage names `#44..#53, #57..#59` (Tokyo Tower Eve/Night, Sunshine 60, Rainbow Bridge, National Diet Bldg, Tokyo Station, Inokashira Park, Togakushi Shrine, Metro Gov Bldg, Shinjuku, Dream 1/2, Random); 4 beginner/rule notices `#13, #54, #60, #61`; `#72` (`ダイレクトキー`); `#55` (`C.MSG` 18×18 font). Note: `#68` has typo `HANDYCAP` (fixable to `HANDICAP`) |
| `0_CL00.D` | Battle Clear (Dragons of Heaven) | `#00..#04`, `#10`, `#11`, `#13`, `#15` | 9 | 4bpp `36×40`..`256×256` | 5 glowing blue kanji names `#00..#04` (`神威`, `昴流`, `空汰`, `嵐`, `護刃`); stone-seal relief panels `#10/#11` (`天の龍の封印は護られた`) and carved names on `#11/#13/#15` |
| `0_CL01.D` | Battle Clear (Dragons of Earth) | `#00..#04`, `#10`, `#11`, `#13`, `#15` | 9 | 4bpp `44×72`..`256×256` | 5 glowing red kanji names `#00..#04` (`封真`, `星史郎`, `遊人`, `那吒`, `草薙`); purple stone-seal relief panels `#10/#11` (`地の龍が解き放たれた`) and carved names on `#11/#13/#15` |
| `0_G000.D` | Gallery hub (page 1) | `#00..#14`, `#30` | 16 | 4bpp `156×32`, `212×44` | 15 kanji category headers (`#00..#10` fighters, `#11` `八頭司颯姫`, `#12` `蒼軌征一狼`, `#13` `玖月牙暁`, `#14` `その他`) + `#30` (`夢見 gallery`) |
| `0_G001.D` | Gallery hub (page 2) | `#00..#14`, `#30` | 16 | 4bpp `156×32`, `212×44` | Exact duplicate copies of `G000.D` `#00..#14` and `#30` — **must update alongside `G000.D`** |
| `0_G002.D` | Gallery sub-view | `#00..#14`, `#15` | 16 | 4bpp `156×32`, `212×44` | Exact duplicate copies of `G000.D` `#00..#14` and `#30` (at index `#15`) — **must update alongside `G000.D`** |
| `0_GP000.D`..`0_GPA00.D` | Gallery Command List (11 fighters) | `#00` in each of 11 files | 11 | 8bpp `640×480` | Full-screen per-character move-list tables (`GP000`, `GP100`, `GP200`, `GP300`, `GP400`, `GP500`, `GP600`, `GP700`, `GP800`, `GP900`, `GPA00`): kanji character name, `超能力技 / コマンド / ゲージ消費量`, move names, command notes, conditions. (Romaji character names already present under kanji; check against `glossary.md`.) |
| `0_LD00.D`..`0_LD0A.D` | Battle loading screen (P1 side, 11 fighters) | `#04` in each of 11 files | 11 | 4bpp `80×16` | Fighter kanji name (`#05` is already romaji, `112×14`) |
| `0_LD10.D`..`0_LD1A.D` | Battle loading screen (P2 side, 11 fighters) | `#04` in each of 11 files | 11 | 4bpp `80×16` | Fighter kanji name (`#05` is already romaji, `112×14`) |
| `0_LDT0.D` | Tutorial loading screen (Satsuki) | `#03`, `#04`, `#09` | 3 | 4bpp `204×102`, `156×32` | `#03/#04`: `予兆 Introduction` (+ shadow); `#09`: `八頭司颯姫` (`#10` already `Satsuki Yatouji`) |
| `0_LDT1.D` | Tutorial loading screen (Seiichiro) | `#03`, `#04`, `#09` | 3 | 4bpp `204×102`, `156×32` | `#03/#04`: duplicate `予兆 Introduction` (+ shadow); `#09`: `蒼軌征一狼` (`#10` already `Seiichiro Aoki`) |
| `0_OP00.D` | Options screen header | `#00` | 1 | 4bpp `236×56` | `獣 option` (single kanji `獣` beside `option`; all other Option labels in `OP00..OP04` already English) |
| `0_SR00.D` | Staff Roll fonts | `#00..#05` | 6 | 4bpp `240×240` | Font sheets for `1_PFS.B` Staff Roll (already contain 24×24 & 14×14 uppercase `A-Z` and `0-9`; edit only if lowercase/extra symbols wanted) |
| `2_TEACH.D` | Tutorial (Introduction) | `#00..#03`, `#21..#32`, `#34..#37`, `#43`, `#47..#51`, `#53..#55`, `#61..#63` | 32 | 4bpp `36×16`..`256×256` | 11 button tags (`ガード`, `強攻撃`, `ダッシュ`×2, `方向キー`, `スライドダッシュ`×2, `バリアガード`, `チャージボタン`, `弱攻撃`, `攻撃ボタン`); 17 topic titles (`クイックダッシュについて` [dup `#21`/`#22`], `サイキックインパルス`, `バリアブレイクについて`, `連続攻撃について`, `超能力技のサンプル`, `PSYゲージ・チャージ`, `普通の攻撃について`, `スライドダッシュについて`, `移動について`, `バリアガードについて`, `ティーチについて`, `ダッシュについて`, `回避バリアについて`, `PSYインパルスについて`, `掴み攻撃について`, `ガードについて`); `#34` (`PSYゲージ減少`), `#43` (`予兆`), `#61` (`PSYゲージ`); `#51` (`T.MSG` 12×12 font) |
| `0_FONT.TIM`, `2_FONT.TIM` | Unused leftover fonts | `#00` each | (2) | 4bpp `256×256` | Never loaded by EXE or overlays (`docs/re/text.md`); no redraw required |

---

## Verified clean groups (no Japanese UI text)

- **Already 100% English:** `0_OP01.D..0_OP04.D`, `0_OPTN.D`, `0_G003.D`, `0_GC00.D..0_GC0E.D` (`COMMAND`, `SOUND`, `OPENING`, `ENDING`, `SPECIAL` thumbnails), `0_GP099.D` (`SOUND GALLERY`), `1_BTL.D` (unused PF2 copy), `2_BTL.D` (battle HUD), `2_CNAME.D` (battle character names), `2_PMENU.D` (pause menu), `2_RESLT.D` (VS result screen), `2_SCR.D` (duplicate of `1_BTL.D`).
- **Pure artwork / VFX / models (zero UI text):** `0_BAN.TIM` (Bandai), `0_TAI.TIM` (Taito), `0_SAKU.TIM` (feathers), `0_ICON.D` (memory card `X` icon), `0_TT02.D` (Earth bg), `0_CL02.D..0_CL0B.D` (character full-body art), `0_CS01.D` (portraits), `0_E10.TIM..0_E1A.TIM` (11 character ending stills), `0_GP*.D` (all 259 non-command-list gallery stills; diegetic art in `GP310`/`GPE05` is anime background), `0_LD99.D` (`VS`/`LOADING`), `0_OB00.TIM..0_OB15.TIM` (options bg, has English `BEAST`), `0_SR01.D..0_SR0B.D` (44 sepia credits stills), `1_CFACE.D` / `2_CFACE.D` (portraits), `2_WALLN.D` (white wall), `3_G00.DT..3_G0B.DT` (all 465 unique 3D stage textures), `4_COM.D` & `4_JYU0/1.D` (battle VFX).
- **Character 3D textures (`4_P*.D`, 4,476 TIMs):** character model textures (face, clothes, weapons). **Not yet individually inspected** — verify in Phase 8 emulator tour that no character holds readable Japanese UI/banner textures.
- **3D HMD battle overlays (`2_PM*.H`, LZSS):** `2_PMGO.H` / `2_PMNM.H` / `2_PMAL.H` etc. are 3D polygon models (`0x50` HMD); **verified 100% English** (`READY`, `GO`) in live Phase 2 battle shots (`work/qa/btl_3d/sheet.png`), no Japanese text. **verified**.

---

## Duplicate-asset map (edit every copy together)
- Kanji fighter names (`156×32`): identical across `0_CS00.D#20..#30`, `0_G000.D#00..#10`, `0_G001.D#00..#10`, `0_G002.D#00..#10`.
- Guide kanji names (`156×32`, Satsuki & Seiichiro): identical across `0_TT01.D#25..#26`, `0_G000..G002.D#11..#12`, `0_LDT0.D#09`, `0_LDT1.D#09`.
- `夢見 gallery` (`212×44`): `0_G000.D#30`, `0_G001.D#30`, `0_G002.D#15`.
- `予兆 Introduction` (`204×102`): `0_LDT0.D#03..#04` and `0_LDT1.D#03..#04`.
- `クイックダッシュについて` (`136×12`): `2_TEACH.D#21` and `2_TEACH.D#22`.
- `0_ASAVE.D` and `0_MCMSG.D` share identical wording on 14 memory-card prompts (keep translations consistent via one shared TSV!).
- `0_LD00..0A.D#04` and `0_LD10..1A.D#04` are P1/P2 pairs for the 11 fighters.

## English redraws
- `script/gfx.tsv` (labels, `G:<pack>#<TIM>`; `H:` = text shared by the command lists) and `script/lists.tsv` (command lists, `L:<list>:<row>:<x range>`) hold the English. `python -X utf8 tools/gfx.py` redraws 237 pictures (226 labels and tiles, copies included, plus the 11 command lists with their 218 text fields) from the original dump into `work/gfx/` with before/after sheets (13 s). It fails if a row does not fit, or if any id in `docs/re/graphics_ids.txt` (the inventory: this survey plus every command-list field) is not drawn. `gfx.insert(assets)` writes them into an unpacked asset folder; phase 7 has to call it from `build.py`.
- `tools/gfx_seals.py` draws the Clear screen (stone plaque, ring of names) and widens the Arashi sprite to 48×48 in the `1_PFS.B` sprite table. `tools/gfx_lists.py` draws the eleven command lists; where the fighter covers the faction emblem (lists 2, 3, 6, 8, A) the English word sits level beside the name instead.
- Edit copies in `gfx.tsv` once: pictures with the same pixels are matched automatically.
