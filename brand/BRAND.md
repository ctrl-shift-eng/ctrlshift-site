Ctrl Shift Engineering (CSE) is an independent engineering studio: custom software, developer tools, games and experimental products. The identity should read like a technology company from 1978 that is building products for tomorrow — 1970s NASA graphic standards, Nintendo-level clarity, and the legends, labels and enamel of retro consumer electronics.

**Tagline:** Build Curious Things.

## Principles

1. **Simplify relentlessly.** Every element must earn its place. If removing it changes nothing, remove it.
2. **Make it physical.** Every layout must work painted on a van, printed on a box, or dye-subbed on a keycap. Flat colour, solid shapes, no effects.
3. **Use strong grids.** Everything sits on the 12-unit module (`space-3`) taken from the mark.
4. **Playful, not childish.** Bright colour blocks and rounded forms; precise grids and technical labels.
5. **Recognizable without the name.** The four-colour 2×2 mark must stand alone.
6. **Timeless over trendy.** No gradients, glows, glassmorphism, neon or stock illustration.
7. **A system, not a logo.** Reuse tokens and geometry; never invent one-off values.

## Voice and copy

- Plain, confident, a little curious. Short declarative sentences. "We build tools. Some of them are games."
- Sentence case for UI, headings and buttons ("Start build", not "Start Build"). UPPERCASE only in the `label` style (hardware labels, eyebrows, tags) and in wordmark lockups.
- Technical and specific beats adjectival: model numbers, revisions, dates, platforms ("CSE-WB-01 · Rev A").
- Write "we" for the studio, "you" for the reader. No emoji in brand material; the `>_` prompt is our only glyph flourish.
- The tagline always ends with a full stop: "Build Curious Things."

## Logo

The mark is four rounded cells in a 2×2 grid: **C** (`cobalt`, top-left), the prompt **>_** (`mark-prompt`: `charcoal` on light, `ivory` on dark, top-right), **S** (`red-orange`, bottom-left), **E** (`mustard`, bottom-right). Each letter is a solid cell cut by open slots; every slot, and both prompt strokes, is exactly the same thickness.

Construction (units, 1 module M = 12u; see Assets › Construction):

| Element | Value |
|---|---|
| Cell | 96u (8M) square, corner radius 20u |
| Gutter | 12u (1M) |
| Mark | 204u square |
| Cutout thickness (all slots, prompt strokes) | 12u (1M) |
| Slot ends and slot mouths | 6u radius (half the cutout) |
| Spine left by every slot | 36u (3M) |
| Upper / lower slot bands | 24–36u / 60–72u in every cell |
| C slot | 42–54u — the one optical exception, centred on the cell |
| Prompt | chevron at 45° (30→48→66u), underscore on the lower band (y 66u) |

- S is 180° rotationally symmetric: upper slot from the right, lower slot from the left, both 60u deep.
- The prompt's chevron ends and underscore sit on the same bands as the S and E slots, so the four cells share one horizontal rhythm.
- Cutouts are transparent in every production SVG (compound paths, `evenodd`), so the ground shows through.

Lockups — use the files in Assets › Logos; never retype the wordmark:

- **Horizontal** (default): mark + two-line wordmark "CTRL SHIFT / ENGINEERING" in Open Cherry, cap height 48u, each line's caps on its cell row's 24–72u band, 36u from the mark.
- **Stacked**: mark above the two lines; "ENGINEERING" spans exactly the mark width.
- **Compact**: mark + one-line name; for headers and footers under 48px tall.
- **Icon**: the mark alone (avatars, favicons, app icons, merch).
- **Micro**: four plain tiles, no letters — only below 32px (favicons at 16px).

Rules: clear space ≥ 36u around the mark (scale with it); full mark ≥ 32px / 10mm; horizontal lockup ≥ 120px / 30mm wide. Light grounds use `-light`; `charcoal` or dark photos use `-dark`; cobalt or red-orange fields use `-mono-ivory`; mustard fields use `-mono-charcoal`. Never recolour or reorder the cells, add outlines, shadows or gradients, rotate the mark, or place the full-colour mark on red-orange, mustard or busy imagery.

## Colour

The five approved colours are flat and fixed in every theme: `cobalt` #2563EB, `charcoal` #1F1F1F, `red-orange` #FF3F00, `mustard` #F4C430, `ivory` #FAF9F6.

- `ivory` (`surface`) dominates. Aim for ≥ 60% ground in any composition; the brand colours appear as bold functional blocks (bars, tiles, stripes, buttons), never as tints, washes or gradients.
- Use the brand colours in mark order (cobalt, charcoal, red-orange, mustard) whenever they appear together as bars or quadrants.
- Semantic roles: `accent` (cobalt) for primary actions and selection; `signal` (red-orange) for alerts, destructive actions and launch-critical labels; `highlight` (mustard) for in-progress states and hazard bands.
- Text pairs that pass WCAG AA: `ink` on `surface`/`surface-2`; `ink-muted` on both; `on-accent` (ivory) on `accent` 4.91:1; `on-signal` (charcoal) on `signal` 4.68:1; `on-highlight` (charcoal) on `highlight` 10.04:1; `accent-ink` and `signal-ink` for coloured text on `surface`.
- Never: ivory text on red-orange at body size (3.34:1), red-orange body text on ivory (3.34:1; use `signal-ink`), mustard text on ivory (1.56:1), or cobalt text on charcoal (3.19:1; use `accent-ink`).
- Dark theme: `surface` becomes `charcoal`, the mark's prompt cell turns `ivory`, and coloured text swaps to the lighter `accent-ink` / `signal-ink` values. Fills stay the approved hex values.
- Focus: a solid 2px `focus` ring at 2px offset on every interactive element.

## Typography

- **Open Cherry** (`display`) — wordmarks, display and headings. One weight (400, which reads bold). Set display sizes with +0.01–0.03em tracking; never below 16px; never for paragraphs. It has caps, lowercase, figures and basic punctuation only — no accented letters, so fall back to `sans` for non-English headings.
- **IBM Plex Sans** (`sans`) — body copy and UI, weights 400 and 600.
- **JetBrains Mono** (`mono`) — labels, captions, code, spec tables, model numbers. `label` is uppercase with +0.08em tracking.
- **Excalifont** (`hand`) — handwriting, from Excalidraw (SIL OFL 1.1). Only on grid paper and sketch-style diagrams: `hand-xl`, `hand-l`, `hand`, `hand-s`. Never for UI, buttons, navigation or body copy.
- Use the type styles by name: `display-xl`, `display-l`, `heading-1`–`heading-3`, `body-l`, `body`, `body-strong`, `body-s`, `label`, `caption`, `code`, and the `hand-*` styles. Do not add sizes.
- Two families on any one surface is the norm (display + one of sans/mono); all three only in documentation and packaging. Grid paper adds `hand` on top of its `label` title block.

## Grid, spacing and shape

- Base module `space-3` (12px) — the mark's gutter and cutout. Spacing steps: `space-1` 4 · `space-2` 8 · `space-3` 12 · `space-4` 16 · `space-6` 24 · `space-9` 36 · `space-12` 48 · `space-18` 72 · `space-24` 96.
- Layout: 12-column grid, `space-6` gutters (mobile) / `space-12` (desktop), max content width 1152px (12 × 96).
- Radii: `radius-sm` 6 (tags, inputs) · `radius-md` 10 (buttons, cards) · `radius-lg` 20 (large tiles, splash panels) · `radius-cell` 20.8% (any square tile that echoes a mark cell) · `radius-pill` for pills and slot shapes.
- Borders over shadows: `border-hair` in `line` for dividers, `border-control` in `line-strong` for controls, `border-plate` in `ink` for data plates. No drop shadows anywhere in the brand.
- Stripes are the brand's only pattern: horizontal colour bars in mark order (livery, packaging, banners) or 45° `highlight`/`ink` hazard bands (once per surface).

## Grid paper

The engineering pad is the studio's sketching surface: `surface` paper, a 12px grid in `grid-line` with a `grid-line-major` line every 48px, and notes in Excalifont written with three pens.

- `pen-blue` (cobalt): the default pen for notes, boxes and arrows.
- `pen-red` (red-orange): corrections, circles, "!" and questions; `hand` (24px) or larger on light paper.
- `marker` (mustard): a highlighter swipe behind a word or two (`cse-marker`), never a pen colour. Text on it in `ink` or `pen-blue`.
- `ink` (charcoal): checklists and anything final.
- Snap text and shapes to the 12px grid; draw shapes with rough double-pass strokes (~2.2px, round caps). One highlighter per idea, one red circle per section.
- Printed pads (Assets › Paper, US Letter and A4) use 4mm squares with a major line every 16mm and a ruled title block: mark, "CSE - ENGINEERING PAD", Project / Sheet / Date.
- In the dark theme the paper becomes a blueprint: ivory lines on charcoal, pens on their light variants.

## Iconography and imagery

- Icons: a simple outline set at 1.5px stroke with rounded caps and joins, matching the mark's round terminals. Recommended source: Lucide (ISC licence). The `>_` prompt is a brand glyph, not a general icon.
- Imagery: real hardware, workbenches, product screenshots on `surface-2`. No stock people, no 3D blobs, no AI-generated illustration.
- Diagrams: `ink` lines at `border-control`, `caption` labels, brand colours only for the one thing the diagram is about.

## Brand architecture

- Ctrl Shift Engineering is the parent. Products and games may have their own names and identities.
- Endorse every product with the compact lockup or the line "A Ctrl Shift Engineering product" in `caption`, placed in a footer, splash screen or box back — never larger than the product's own name.
- Products may keep the four-colour bar or stripe set as a quiet family signal while using their own palette elsewhere.
