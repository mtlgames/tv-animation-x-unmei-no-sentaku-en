# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-31 playtest - x_en.cue sha1 b943de0f9e84
Playtested all modes across 4 live agent sessions on the release candidate:
- `work/playtest/pt1_arcade` (Title, Main Menu, Battle Mode, all 10 fighters, Styles, Direct Key, Battle Load/HUD, Pause, Quit): 0 issues.
- `work/playtest/pt2_tutorial` (Introduction / Tutorial: Guide Select, Tutorial Load, Tutorial Menu, Contents, all 13 topics, Exit): 4 layout issues below (all fixed and re-verified live on cold-boot replay).
- `work/playtest/pt3_vs_option` (VS Mode Character/Direct Key/Handicap/Stage Select/Battle/Pause; Option: Game Setting, Display Adjust, Key Config, Sound Setting, Memory Card Save/Load/Overwrite): 0 issues.
- `work/playtest/pt4_gallery` (`unlocked.mcd`: Gallery grid all 15 categories, Heaven & Earth Command Lists, Sound Gallery BGM/SE, live subtitled Ending FMVs `ED_1.STR` & `ED_2.STR`): 0 issues.

Evidence: `work/playtest/pt2_tutorial-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0021-0022 - text - Tutorial (About Barrier Break) - First caption line overlaps directly on top of the yellow D-PAD button pill (and its final letter reaches the right screen edge), making both illegible - "Get close and" overlapping "D-PAD" / "STRONG ATTACK" / "press this." (fixed in `tools/asm/english.asm`: restored line 1 above pill at `0xffaa` and aligned `a0=58`; re-verified live in `work/qa/repro_tut_bb/f015600.png`)
- [x] step 0024 - text - Tutorial (About PSY Impulse) - First caption line overlaps directly on top of the red ATTACK BUTTON pill, making both illegible - "While down," overlapping "ATTACK BUTTON" / "mash this." (fixed in `tools/asm/english.asm`: restored line 1 above pill at `0xffaa`; re-verified live in `work/qa/repro_tut_verify/sheet.png`)
- [x] step 0034 - text - Tutorial (About Retreat Barrier) - First caption line overlaps directly on top of the blue BARRIER GUARD button pill, making both illegible - "When sent flying" overlapping "BARRIER GUARD" / "press this." (fixed in `tools/asm/english.asm`: restored line 1 above pill at `0xffaa`; re-verified live in `work/qa/repro_tut_verify/sheet_2.png`)
- [x] step 0035 - text - Tutorial (About Grab Attacks) - First caption line overlaps directly on top of the red STRONG ATTACK button pill, making both illegible - "Get close, then" overlapping "STRONG ATTACK" / "LIGHT ATTACK" / "press together." (fixed in `tools/asm/english.asm`: restored line 1 above pill at `0xffaa`; re-verified live in `work/qa/repro_tut_fix/f014652.png`)
