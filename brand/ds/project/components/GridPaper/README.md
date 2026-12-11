# GridPaper

The engineering-pad surface: ivory paper, a charcoal 12px grid with a heavier line every 4 squares, and notes written by hand in Excalifont. Use it for sketches, whiteboard-style diagrams, blog headers, slide backgrounds, workshop handouts and the printed CSE engineering pad.

**Consumer provides:** the container size (snap width and height to multiples of 12px, ideally 48px) and the notes and drawings. Apply `cse-grid-paper` to the container; put text in `hand-*` styles.

**The three pens**
- `pen-blue` (cobalt) is the default pen: notes, labels, boxes, arrows.
- `pen-red` (red-orange) is the correction pen: circles, arrows, "!" and questions. Only at `hand` (24px) or larger on light paper.
- `marker` (mustard) is a highlighter, never a pen: a swipe behind a word or two (`cse-marker`). Text on it is `ink` or `pen-blue`, never `pen-red`. Mustard text on ivory is unreadable (1.56:1).
- `ink` (charcoal) for checklists and anything that must read as final.

**Rules**
- Text sits on the grid: `hand-xl` 48/48, `hand-l` 32/36, `hand` 24/36, `hand-s` 18/24; set `top` on 12px steps.
- Drawn shapes are rough: double-pass strokes about 2.2px wide, round caps, slight overshoot at corners. Never perfect rectangles or a different stroke style.
- At most one `marker` swipe per idea and one red circle per sheet section. If everything is highlighted, nothing is.
- Title block: on printed pads and anything presented as a sheet, keep the 48px charcoal-ruled header (mark, "CSE · Engineering pad", Project / Sheet / Date in `label` with handwritten values).
- Handwriting is for annotation, not UI: never set buttons, navigation or body copy in `hand`.
- Dark theme: the grid flips to ivory lines on charcoal (blueprint), and the pens move to their light variants automatically.
