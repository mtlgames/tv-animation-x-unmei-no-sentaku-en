# TV Animation X: Unmei no Sentaku English translation

Unofficial English fan translation of **TV Animation X: Unmei no Sentaku** (PlayStation, Bandai, 2002, `SLPS-03459`):
the source text, graphics scripts, assembly hooks, and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a
memory card (`.mcd`) or screenshot helps most.

## Translation status

| Part | Status |
|---|---|
| Ending FMVs (`ED_1.STR`, `ED_2.STR`) and the tutorial's spoken lines | Translated (runtime English subtitles) |
| Menus, move names, tutorial, memory card dialogs, save title | Translated |
| Title screen, mode cards, clear seals, command lists, graphics with text | Translated (all 237 Japanese-bearing graphics redrawn; `HANDYCAP` fixed to `HANDICAP`) |
| Credits roll | Translated (all 415 lines in English) |
| Name entry | None in this game |
| Opening song (*eX dream*) and short in-game voice clips (victory, clear, ending stills, gallery sound test) | Left in Japanese (no on-screen text box in original; see `docs/decisions.md` D11) |

Known issues:
- None critical. See [Issues](../../issues) for player reports.
- **Standing choices** (`docs/decisions.md` D9–D11): duplicated kanji+romaji names on battle loading screens and the
  staff roll are shown once in English; on the five Dragons of Earth gallery command lists, a very faint residual
  outline of the kanji 龍 (~6 brightness levels) remains behind the translucent table panel; voice clips outside the
  two ending movies and the tutorial remain unsubtitled; one line in `ED_1.STR` (`F:1:04`, "20 parfaits") transcribes a partially
  mumbled word.
- **Cold boot required:** do not load savestates made on the Japanese disc (or an older patch version) into the
  patched disc; start from a cold boot or a PlayStation memory card (`.mcd`).

## Supported base dump (Redump)

Patch applies to **Track 1** of the Redump dump of *TV Animation X - Unmei no Sentaku (Japan)* (`SLPS-03459`). Keep
your original `.cue` and Track 2 `.bin` alongside the patched Track 1 `.bin`.

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---:|---|---|---|
| `TV Animation X - Unmei no Sentaku (Japan).cue` | 252 | `372E3D47` | `1f023b6dba849bf5e5f4db4e4283f296` | `ca404b17a7c9d670bc7e13980ab1dd8f49e0832e` |
| `TV Animation X - Unmei no Sentaku (Japan) (Track 1).bin` | 378,272,160 | `B205435C` | `8d3194450d5b5e5e4652855901562934` | `c62b67ead09ee3e8702ceea31cfdcb5f355cf10a` |
| `TV Animation X - Unmei no Sentaku (Japan) (Track 2).bin` | 33,871,152 | `72DBEE1E` | `8a57d0c0c00a1df88934c3e2eec6f8d0` | `db68bf3349ece8300d06e45037431773edd5ae25` |

Tested in **PCSX-Redux** (QA fork qa-3, with Japanese BIOS `SCPH-5500`).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English (`c_msg`, `t_msg`, `staff`, `save_title`, `gfx.tsv`, `lists.tsv`, `fmv.tsv`). Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain, ARMIPS assembly hooks, graphics redraw scripts, lint, QA tour, release builder. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes (`disc.md`, `text.md`, `graphics.md`, `media.md`). |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/tv-animation-x-unmei-no-sentaku-en
cd tv-animation-x-unmei-no-sentaku-en
# copy your Redump-style dump (.cue + 2 tracks) to rom/, with the file names listed in rom.sha1
#   Track 1: 378,272,160 bytes, SHA-1 c62b67ead09ee3e8702ceea31cfdcb5f355cf10a
#   Track 2:  33,871,152 bytes, SHA-1 db68bf3349ece8300d06e45037431773edd5ae25
#   (the build refuses any other dump)
# unpack mkpsxiso 2.30 (https://github.com/Lameguy64/mkpsxiso/releases) into tools/mkpsxiso/
# unpack armips into tools/armips/
python -X utf8 build.py                                # -> build/x_en.cue + x_en.bin (Track 1) + x_en_track2.bin
python -X utf8 tools/check.py                          # tests + text lint + box gate + write-range check
```

## Credits

- **Translation, reverse engineering & tooling:** mtlgames, with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google). Corrections are very welcome.
- **Fonts:** custom 1bpp Latin bitmap font (`tools/latin.py`, MIT); Liberation Serif / Sans 2.1.5 (SIL OFL 1.1) and Liberation Sans Narrow 1.07.5 (Liberation Font License / GPLv2 with font exception) rendered into picture graphics (see `docs/fonts.md`).
- **Tools used:** `mkpsxiso` / `dumpsxiso`, `armips`, `xdelta3`, PCSX-Redux.

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Bandai's and is included only so
the translation can be checked against it. TV Animation X: Unmei no Sentaku is (c) CLAMP/Kadokawa Shoten/TV "X"
Production Committee, (c) Bandai 2002; this project is not affiliated with them.
This is an unofficial fan translation — do not share pre-patched ROMs or disc images.
