# Synopsis

A 2002 PS1 fighting game of the TV anime *X* (CLAMP). The Dragons of Heaven (Seven Seals) protect Tokyo's spiritual
barriers; the Dragons of Earth (Seven Angels) break them. There is no story script: Battle Mode is five fights, a clear
screen, one voiced ending movie per faction and the staff roll. The `scripts:` lines give each chapter's files.

## Who is who
Kamui Shiro is the hero. Fuma Monou, his childhood friend, became his opposite in the Dragons of Earth. Kotori Monou,
Fuma's gentle sister, died and appears as a spirit. Seiichiro Aoki (polite salaryman) and Satsuki Yatoji (flat, terse
computer prodigy) teach the tutorial.

## Movie endings
scripts: fmv.tsv

Dragons of Heaven (`F:1`): Tokyo is saved. Shiyu Kusanagi meets Yuzuriha Nekoi in a plaza, late; Subaru Sumeragi takes
leave of his grandmother; Fuma, freed, stands under the tree and speaks to the Kamui who gave his life for him; Kotori
and Kamui, both spirits, look on.
Dragons of Earth (`F:2`): Tokyo burns. Kamui understands how to win Fuma back and lets himself be run through; Fuma,
himself again, recalls their childhood promise (Kamui protects Kotori, Fuma protects Kamui) and makes a new one.

## Tutorial and system
scripts: t_msg.json save_title.json gfx.tsv

Short captions beside button pictures, menu help, pause and memory card messages.

## Moves
scripts: c_msg.json lists.tsv

The move names of the Direct Key menu and the eleven gallery command lists with their notes. A name must be the same in
both.

## Staff roll
scripts: staff.json

## Tutorial speech
scripts: voices.tsv

The guide's spoken lines, shown as subtitles: the same 43 lines by Seiichiro (`V:0`, polite) and Satsuki (`V:1`, flat and
terse). `V:guide:bank:program`; bank 0 is the introduction, banks 1 to 13 are the lessons. The build wraps them: at most
three rows of 36 letters.
