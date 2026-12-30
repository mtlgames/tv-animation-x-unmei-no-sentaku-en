# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/latin.py` | Drawn for this project, version 1 | MIT, same as repo | yes | Direct Key, tutorial, staff roll | 95 printable ASCII cells, scaled to 9×18, 6×16 and 12×24 with a shadow. Staff pairs share a 24×24 cell. |

The console renders the memory card title with its own system font. The patch contains only the title string for this field.
