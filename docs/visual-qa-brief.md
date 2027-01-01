# Visual-QA reviewer brief - TV Animation X: Unmei no Sentaku

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet;
- D9: the original Japanese disc showed cast and character names twice (kanji + romaji) on loading screens and in the
  staff roll; the English patch shows each name once and blanks the duplicate row/picture, so blank lines between
  rows in the staff roll and single names on loading screens are intentional;
- D10: on the Dragons of Earth gallery command lists (Fuma, Seishiro, Yuto, Nataku, Kusanagi), a very faint residual
  outline of the kanji 龍 (~6 brightness levels) remains behind the translucent white table panel in the upper-right
  corner; this is accepted per D10;
- D11, D12: spoken Japanese battle/victory/clear/ending-still voice clips have no on-screen subtitles (only the two
  ending FMVs ED_1.STR and ED_2.STR and the tutorial's speech are subtitled);
- PS1 480i interlaced display: single-field scanline alternation in PCSX-Redux captures is identical to the original disc;
- Original unmodified English UI art: `THE SELECTION OF THE DESTINY`, `TYPICAL TECHNIQUES`, `PRESS START button`,
  `BATTLE`, `VS`, `GALLERY`, `OPTION`, `INTRODUCTION`, `COMMAND`, `SOUND`, `OPENING`, `ENDING`, `SPECIAL`, `YES`/`NO`,
  `SAVE DATA`/`LOAD DATA`, `READY`/`GO`, `WIN`/`LOSE`, `KAMUI` etc. are original disc art (only `HANDYCAP` was fixed to
  `HANDICAP`);
- Diegetic Japanese background art in anime gallery stills (non-UI anime screenshots) and decorative ancient-script
  glyphs on the Clear screen stone ring (the inner ring of mystic symbols is fantasy calligraphy, not Japanese);
- Staff roll `S:0102` ("Satoshi Tasaki"): the original disc inconsistently spelled 田崎 聡 as `SATOSHI TASAKI` in
  Character Design (`S:0033`) and `SATOSHI TAZAKI` in Illustration (`S:0102`); both are normalized to `Satoshi Tasaki`;
- Staff roll final copyright (`S:019D` / `S:019E`): per `docs/polish.md`, `(C)CLAMP/Kadokawa Shoten/` and
  `TV "X" Production Committee  (C)BANDAI 2002` run across the last two rows so the blank spacer `S:019C` stays intact
  and "TV" + full "Production Committee" fit within the 48-character line limit without abbreviating;
- `view_lessons/sheet_4` (`viewer.lua` synthetic 480i pause-menu hook): `viewer.lua` invokes the 240p tutorial lesson
  overlay while the 480i `NEXT / CONTENTS / EXIT` menu is open, causing the top button pill to appear at `y=156` behind
  line 1 on **both** `tour_jp/view_lessons/sheet_4.png` and `tour/view_lessons/sheet_4.png`. In live 240p tutorial
  gameplay (verified by playtest on all four lessons), line 1 (`0xffaa`) sits cleanly above the button pill with zero
  overlap, matching the original Japanese game.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
