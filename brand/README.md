# Ctrl Shift Engineering — brand source

Build Curious Things.

| Path | What |
|---|---|
| `BRAND.md` | Brand guidelines (same text as the published design system) |
| `svg/` | Production SVGs: marks, lockups (horizontal / stacked / compact; light, dark, mono), app icons, favicon, construction grid. Generated — do not hand-edit. |
| `png/` | Raster exports for app stores, avatars, slides |
| `tokens/tokens.json` | Design tokens (colour per theme, type, spacing, radius, borders) |
| `tokens/tokens.css` | CSS variables + type classes, light/dark (`data-theme` or `prefers-color-scheme`) |
| `tokens/components.css` | Button, Tag, DataPlate styles |
| `tokens/mark-geometry.json` | Every number in the mark's construction |
| `fonts/` | Open Cherry (MIT), Excalifont Latin subset (OFL 1.1, from Excalidraw). IBM Plex Sans and JetBrains Mono load from Google Fonts (OFL). |
| `print/` | Printable grid-paper engineering pads (Letter, A4) |
| `src/build.py` | Generates every SVG from the geometry constants |
| `src/tokens.py` | Generates the token files |
| `ds/` | Source files of the published design system (previews, READMEs) |

Rebuild: `pip install fonttools playwright && python3 src/build.py && python3 src/tokens.py && python3 src/previews.py && python3 src/gridpaper.py`
