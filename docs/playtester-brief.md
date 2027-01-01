# Playtester brief - TV Animation X: Unmei no Sentaku

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (build under test: `build/x_en.cue`), a session dir of your own, and a goal. Optional: `--sav` (e.g.
  `work/saves/unlocked.mcd`) or `--state` to start near the scene.
- Turn budget (default 60–80 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes below, `glossary.md` for names, and `docs/visual-qa-brief.md` for standing non-bugs (D9–D11).
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/x_en.cue --bios tools/bios/scph5500.bin --wait 1600
python -X utf8 tools/skill.py play.py SESSION circle --wait 120
python -X utf8 tools/skill.py play.py SESSION down circle --gap 40 --wait 120
python -X utf8 tools/skill.py play.py SESSION --back 1
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it.

## Genre notes (PS1 3D Arena Fighter — *TV Animation X: Unmei no Sentaku*)
- **Controls (Japanese PS1 layout):**
  - `start`: press on Title screen (after Bandai/Taito/intro fades, ~1500–2000 frames) to enter Main Menu; pauses during battle or skips opening movie (`OP.STR`).
  - `circle`: Confirm / Select in menus; Heavy / Special attack in battle.
  - `cross`: Cancel / Back in menus; Guard in battle.
  - `square`: Light attack in battle; on Character Select, opens/toggles Direct Key customization or info.
  - `triangle`: Dash / Jump in battle; toggles HUD (`DISP OFF`) in Gallery Command List.
  - `up` / `down` / `left` / `right`: navigate menus and character/stage/gallery grids.
  - `l1` / `r1` / `l2` / `r2`: Direct Key shortcuts in battle; page switching in some menus.
- **Screen timing:** PS1 disc loads and fades take ~60–180 frames (`--wait 120` to `--wait 240` after menu transitions; `--wait 450` when loading a 3D battle or tutorial stage).
- **Menus to verify:**
  - Title screen -> Auto-Save notice (if enabled / first boot with empty card) -> Main Menu (Omen/Introduction, Kamui/Battle Mode, Face-Off/VS Mode, Dreamgazer/Gallery, Beast/Option).
  - Character Select -> Normal / Alt styles -> Direct Key (L1/L2/R1/R2 move list) -> Stage Select (VS Mode).
  - Tutorial (Introduction): Guide select (Satsuki Yatoji / Seiichiro Aoki), Tutorial Load, Lessons, Tutorial Menu (`Select an option.`, `Choose a topic.`, topic list).
  - Battle: Loading screen, 3D battle intro (`READY` / `GO`), Pause menu (`start`), VS Result screen.
  - Option: Game, Control, Sound, Memory Card (Save Data / Load Data prompts).
  - Gallery (with `work/saves/unlocked.mcd`): Fighter grid, Command Lists (`COMMAND`), Sound Gallery, Opening, Ending (watch subtitled Heaven/Earth FMVs with `--every 60`), Special stills.
- **Standing non-bugs (do NOT report as issues):**
  - D9: Single English name on loading screens and staff roll (duplicate row blanked).
  - D10: Very faint residual kanji 龍 (~6 brightness levels) behind the white table panel on Earth command lists.
  - D11, D12: Unsubtitled Japanese voice clips outside the two ending FMVs (`ED_1.STR` / `ED_2.STR`) and the tutorial.
  - Original unmodified English UI art (`THE SELECTION OF THE DESTINY`, `TYPICAL TECHNIQUES`, `PRESS START button`, `KAMUI`, etc.) and 480i interlaced scanline alternation.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does, a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.sstate`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned, for the next playtester.
