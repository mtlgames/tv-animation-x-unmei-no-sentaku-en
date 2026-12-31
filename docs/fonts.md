# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/latin.py` | Drawn for this project, version 1 | MIT, same as repo | yes | Direct Key, tutorial, staff roll, ending movie subtitles | 95 printable ASCII cells, scaled to 9×18, 6×16 and 12×24 with a shadow. Staff pairs share a 24×24 cell. |
| `fonts/LiberationSerif-Bold.ttf`, `-BoldItalic.ttf`, `-Italic.ttf`, `fonts/LiberationSans-Bold.ttf` | github.com/liberationfonts/liberation-fonts, 2.1.5 | SIL OFL 1.1 (`fonts/LICENSE-Liberation.txt`) | yes, as pixels in pictures | Picture text (`tools/gfx*.py`) | none |
| `fonts/LiberationSansNarrow-Bold.ttf` | Liberation Fonts 1.07.5 | Liberation Font License, GPLv2 with font exception (`fonts/LICENSE-LiberationNarrow.txt`) | yes, as pixels in pictures | Command lists, small picture labels | none |

The console renders the memory card title with its own system font. The patch contains only the title string for this field.
