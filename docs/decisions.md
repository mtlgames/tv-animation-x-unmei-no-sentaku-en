# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers for unattended runs, given with the harness prompt.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-30 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-30 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-30 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-30 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first (not asked) |
| D5 | 2026-12-30 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); leave the original Japanese logo only if it has no official English version |
| D6 | 2026-12-30 | Specs and plans | need approval, pre-approved | Pre-approved; carry on through every checkpoint |
| D7 | 2026-12-30 | Review agent | claude, codex, opencode, antigravity | codex, through the skill's `review_agent.py` |
| D8 | 2026-12-30 | Publishing | - | Stop at a built and verified release zip: never `gh release create`, never change the repo's visibility |
| D12 | 2027-01-01 | Spoken tutorial lines (both guides) | subtitle, leave (D11) | Subtitle them, drawn at run time. Win, clear, ending-still and gallery clips stay as in D11 |
| D13 | 2027-01-01 | Publishing the rebuilt release | publish the old v1.0, build v1.1 | Ship the new build as v1.0 (the earlier zip was never published), skip the full re-tour, publish it, then clean up. Lifts D8's ban on `gh release create` for v1.0 only; the repo's visibility is still the owner's call |

Defaults the agent picked on its own, for the owner to overrule:

| # | Date | Question | Options | Choice and reason |
|---|---|---|---|---|
| D9 | 2026-12-30 | Names the disc shows twice, kanji plus romaji (loading screens, staff roll) | repeat the English, blank one | One English name; the second row or picture is blank |
| D10 | 2026-12-30 | Faded 天の龍 / 地の龍 emblem on the gallery command lists | keep as art, redraw | Redrawn as HEAVEN / EARTH. A faint piece of 龍 stays under the translucent panel of the Earth lists: it is about 6 levels of brightness and blends with each fighter's artwork |
| D11 | 2026-12-30 | Voice clips with no text on screen (win, clear and ending lines, tutorial narration) | subtitle, leave | Left as they are; only the two ending movies get subtitles. **Tutorial narration overruled by the owner 2027-01-01: see D12** |
