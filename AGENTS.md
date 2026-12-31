# TV Animation X: Unmei no Sentaku (PS1, SLPS-03459) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json). `python tools/skill.py` prints its folder, `python -X utf8 tools/skill.py <script>.py ...` runs one of its scripts from any shell. Read its SKILL.md before ROM, text or QA work; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/x_en.cue + .bin (checks the dump against `rom.sha1` first; `--identity` packs it unpatched)
- Check:    `python -X utf8 tools/check.py`  (tests, lint, box gate, build, write ranges; needs rom/; the pre-commit hook runs this)
- Extract:  `python -X utf8 tools/extract.py check` verifies all four script groups against the original dump. Use `dump` to print fresh JSON without touching translations.
- Smoke:    `python -X utf8 tools/skill.py emu.py build/x_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/x_en.cue --warp tools/debug/warp.lua --out work/states --jobs 4 --resume --sav-cases "work/saves/unlocked.mcd" --sav-route "2400 -;20 start;900 -" --sav-flag 0x8002855A=0xFF` (27 scenes in `tools/debug/scenes.tsv`; single scene: `emu.py ... --script tools/debug/warp.lua --var "SCENE='...'"`; string viewer: `tools/debug/viewer.lua` with `VIEW='c_msg'|'t_msg'|'staff'`; save editor: `tools/debug/save.py`; never ask the user to play to a scene)
- Release:  `python -X utf8 tools/release.py --version X.Y` (phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/skill.py clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Fresh clone: `git config core.hooksPath tools/hooks`, then `python -X utf8 tools/skill.py fetch_emu.py <pcsx|psx-bios|mkpsxiso|armips|xdelta3>`, one call each.

## Paths
- Original disc: `rom/*.cue` + 2 tracks (gitignored; SHA-1s in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked by each build into `work/disc-<name>/tree`.
- Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork qa-3; version and URL in its `SOURCE.txt`; gitignored), BIOS `tools/bios/scph5500.bin`, settings that took keyboard input in `tools/emu-config/pcsx/` (copy `pcsx.json` beside the exe; its Bios path is absolute). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Emulator runs share 8 slots across the machine and wait for a free one: start them in the background, don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
