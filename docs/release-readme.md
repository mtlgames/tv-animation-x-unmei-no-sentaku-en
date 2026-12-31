# TV Animation X: Unmei no Sentaku — English Translation v{VERSION}

Unofficial English fan translation of **TV Animation X: Unmei no Sentaku** (PlayStation, Bandai, 2002, `SLPS-03459`).

No game data is included. You need your own Redump-format dump of the Japanese PlayStation disc (`.cue` + Track 1 + Track 2).

## How to patch

Apply `TV_Animation_X_Unmei_no_Sentaku_EN_v{VERSION}.xdelta` to **Track 1** of your clean dump using
[xdelta UI](https://www.romhacking.net/utilities/598/), [Delta Patcher](https://www.romhacking.net/utilities/704/),
or `xdelta3` from the command line:

```sh
xdelta3 -d -s "TV Animation X - Unmei no Sentaku (Japan) (Track 1).bin" \
  TV_Animation_X_Unmei_no_Sentaku_EN_v{VERSION}.xdelta \
  "TV Animation X - Unmei no Sentaku (EN) (Track 1).bin"
```

Keep your original **Track 2** `.bin` untouched and place it beside the patched Track 1 `.bin`. If you kept the
original filename (`TV Animation X - Unmei no Sentaku (Japan) (Track 1).bin`) in a new folder with the original
Track 2 `.bin` and original `.cue`, the original `.cue` works without any edits (if you renamed Track 1, update the
first `FILE` line in your `.cue` to match).

**Cold boot required:** always start the patched disc from a cold boot (or load a normal PlayStation memory card
`.mcd` save). Do not load emulator savestates taken on the Japanese disc or an earlier patch version.

## Verification hashes

- **Base Track 1 (Redump):**
  `TV Animation X - Unmei no Sentaku (Japan) (Track 1).bin`
  {BASE}
  MD5 `8d3194450d5b5e5e4652855901562934`
- **Base Track 2 (unchanged, keep beside patched Track 1):**
  `TV Animation X - Unmei no Sentaku (Japan) (Track 2).bin`
  33,871,152 bytes, CRC32 72DBEE1E, SHA-1 db68bf3349ece8300d06e45037431773edd5ae25
- **Base `.cue` (unchanged):**
  `TV Animation X - Unmei no Sentaku (Japan).cue`
  252 bytes, CRC32 372E3D47, SHA-1 ca404b17a7c9d670bc7e13980ab1dd8f49e0832e
- **Patched Track 1:**
  {PATCHED}

## Tested emulator

Tested end-to-end in **PCSX-Redux** (with Japanese BIOS `SCPH-5500`).

## Translation status

| Part | Status |
|---|---|
| Ending FMVs (`ED_1.STR`, `ED_2.STR`) | Translated (runtime English subtitles) |
| Menus, move names, tutorial, memory card dialogs, save title | Translated |
| Title screen, mode cards, clear seals, command lists, graphics with text | Translated (all 237 Japanese-bearing graphics redrawn; `HANDYCAP` fixed to `HANDICAP`) |
| Credits roll | Translated (all 415 lines in English) |
| Name entry | None in this game |
| Opening song (*eX dream*) and short in-game voice clips (victory, clear, tutorial narration, gallery sound test) | Left in Japanese (no on-screen text box in original) |

## Known issues and notes

- Duplicated kanji+romaji names on battle loading screens and the staff roll are shown once in English.
- On the five Dragons of Earth gallery command lists, a very faint residual outline of the kanji 龍 (~6 brightness
  levels) remains behind the translucent table panel.
- Spoken voice clips outside the two ending FMVs remain unsubtitled; tutorial instructions are fully translated in
  the on-screen captions.
- One line in the Dragons of Heaven ending FMV ("20 parfaits") transcribes a partially mumbled word.
- Found a bug? Report it at https://github.com/mtlgames/tv-animation-x-unmei-no-sentaku-en/issues (attaching a `.mcd`
  memory card or screenshot helps most).

## Credits & Disclosure

- **Translation, reverse engineering & tooling:** mtlgames, with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google).
- **Fonts:** custom MIT bitmap font; Liberation Serif / Sans 2.1.5 (SIL OFL 1.1) and Liberation Sans Narrow 1.07.5
  (Liberation Font License / GPLv2 with font exception) rendered into graphic tiles.
- **Source & build scripts:** https://github.com/mtlgames/tv-animation-x-unmei-no-sentaku-en

Unofficial fan translation. TV Animation X: Unmei no Sentaku is (c) CLAMP/Kadokawa Shoten/TV "X" Production Committee,
(c) Bandai 2002. Do not distribute pre-patched ROMs or disc images.
