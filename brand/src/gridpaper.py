"""Grid paper: design-system preview card + printable engineering pad sheets.

    python3 src/gridpaper.py
"""
import os, sys, random, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
import previews as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQ = 12          # one square = space-3
MAJ = 48         # major line every 4 squares

# ------------------------------------------------------------ rough strokes
def _j(r, a):
    return r.uniform(-a, a)

def rline(x1, y1, x2, y2, seed=1, wob=1.6, passes=2):
    """Hand-drawn line: two slightly different bowed strokes (rough.js-style)."""
    r = random.Random(seed); d = []
    for _ in range(passes):
        mx, my = (x1 + x2) / 2 + _j(r, wob * 1.5), (y1 + y2) / 2 + _j(r, wob * 1.5)
        d.append(f"M{x1+_j(r,wob):.1f} {y1+_j(r,wob):.1f} Q{mx:.1f} {my:.1f} {x2+_j(r,wob):.1f} {y2+_j(r,wob):.1f}")
    return " ".join(d)

def rrect(x, y, w, h, seed=1):
    return " ".join([rline(x - 2, y, x + w + 3, y, seed), rline(x + w, y - 2, x + w, y + h + 3, seed + 1),
                     rline(x + w + 2, y + h, x - 3, y + h, seed + 2), rline(x, y + h + 2, x, y - 3, seed + 3)])

def rellipse(cx, cy, rx, ry, seed=1, turns=1.12):
    """Loose circling stroke that overshoots its start, like a pen circle."""
    r = random.Random(seed); pts = []
    n = 40; a0 = r.uniform(0, math.pi * 2)
    for i in range(int(n * turns) + 1):
        a = a0 + 2 * math.pi * i / n
        k = 1 + 0.06 * math.sin(i * 0.7 + seed) + i * 0.002
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

def rarrow(x1, y1, x2, y2, seed=1, bend=0.0, head=12):
    r = random.Random(seed)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    nx, ny = -(y2 - y1), (x2 - x1); L = math.hypot(nx, ny) or 1
    cx, cy = mx + nx / L * bend, my + ny / L * bend
    d = f"M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}"
    ang = math.atan2(y2 - cy, x2 - cx)
    for s in (1, -1):
        a = ang + math.pi - s * 0.45 + _j(r, .08)
        d += f" M{x2:.1f} {y2:.1f} L{x2 + head * math.cos(a):.1f} {y2 + head * math.sin(a):.1f}"
    return d

def rcheck(x, y, seed=1, done=False):
    d = rrect(x, y, 16, 16, seed)
    if done:
        d += f" M{x+3} {y+8} L{x+7} {y+13} L{x+18} {y-4}"
    return d

def path(d, cls, w=2.2):
    return f'<path class="{cls}" d="{d}" fill="none" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

# ------------------------------------------------------------ preview card
def preview():
    W, H = 912, 576
    marks = []
    # flow: idea -> prototype -> ship!
    bx = [(48, 264, 132), (240, 264, 168), (468, 264, 120)]
    for i, (x, y, w) in enumerate(bx):
        marks.append(path(rrect(x, y, w, 60, 10 + i * 7), "pb"))
    marks.append(path(rarrow(186, 294, 234, 294, 3, bend=-4), "pb"))
    marks.append(path(rarrow(414, 294, 462, 294, 4, bend=4), "pb"))
    # red circle round "ship!" and note
    marks.append(path(rellipse(528, 294, 82, 46, 7), "pr", 2.4))
    marks.append(path(rarrow(640, 372, 596, 334, 9, bend=-14), "pr", 2.4))
    # mark sketch, right
    ox, oy, c, g = 708, 108, 60, 12
    for i, (dx, dy) in enumerate([(0, 0), (c + g, 0), (0, c + g), (c + g, c + g)]):
        marks.append(path(rrect(ox + dx, oy + dy, c, c, 30 + i * 5), "pb"))
    # slots in the sketch (C, S, E) and prompt
    sl = lambda x1, y, x2, s: path(rline(x1, y, x2, y, s, wob=.8), "pb", 2)
    marks += [sl(ox + 24, oy + 30, ox + c + 4, 51), sl(ox + 24, oy + c + g + 20, ox + c + 4, 52),
              sl(ox - 4, oy + c + g + 42, ox + 36, 53), sl(ox + c + g + 24, oy + c + g + 20, ox + 2 * c + g + 4, 54),
              sl(ox + c + g + 24, oy + c + g + 42, ox + 2 * c + g + 4, 55)]
    px = ox + c + g
    marks.append(path(f"M{px+16} {oy+18} L{px+30} {oy+30} L{px+16} {oy+42} M{px+36} {oy+44} L{px+48} {oy+44}", "pb", 2.4))
    # red annotation on the sketch
    marks.append(path(rarrow(716, 270, 736, 230, 12, bend=-8), "pr", 2.4))
    # todo checkboxes
    marks.append(path(rcheck(54, 446, 21, True), "pi", 1.8))
    marks.append(path(rcheck(54, 482, 22), "pi", 1.8))
    marks.append(path(rcheck(54, 518, 23), "pi", 1.8))
    # underline under headline
    marks.append(path(rline(48, 172, 560, 168, 31, wob=2), "pr", 2.4))

    svg = (f'<svg class="gp-draw" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true">'
           + "".join(marks) + "</svg>")
    tb = f"""<div class="gp-tb">
  <span class="gp-mark">{P.mark(size=24)}</span>
  <span class="label">CSE · Engineering pad</span>
  <span class="gp-field"><span class="label">Project</span><span class="hand-s cse-pen-blue">Workbench</span></span>
  <span class="gp-field"><span class="label">Sheet</span><span class="hand-s cse-pen-blue">03 / 12</span></span>
  <span class="gp-field"><span class="label">Date</span><span class="hand-s cse-pen-blue">Oct 12</span></span>
</div>"""
    words = f"""
<div class="hand-xl cse-pen-blue" style="left:48px;top:108px">Build <span class="cse-marker cse-pen-ink">Curious</span> Things.</div>
<div class="hand cse-pen-blue gp-c" style="left:48px;top:276px;width:132px">idea</div>
<div class="hand cse-pen-blue gp-c" style="left:240px;top:276px;width:168px">prototype</div>
<div class="hand cse-pen-blue gp-c" style="left:468px;top:276px;width:120px">ship!</div>
<div class="hand cse-pen-red" style="left:600px;top:372px">needs tests first!</div>
<div class="hand cse-pen-red" style="left:732px;top:264px">slots = 12u</div>
<div class="hand-s cse-pen-blue" style="left:732px;top:300px">same everywhere</div>
<div class="hand-l cse-pen-blue" style="left:48px;top:396px">todo</div>
<div class="hand-s cse-pen-ink" style="left:84px;top:444px"><s>logo + mark</s></div>
<div class="hand-s cse-pen-ink" style="left:84px;top:480px">keycap <span class="cse-marker">macro pad</span></div>
<div class="hand-s cse-pen-ink" style="left:84px;top:516px">docs site</div>"""
    body = f"""<div class="gp-wrap"><div class="gp cse-grid-paper">{tb}{svg}{words}</div></div>"""
    style = f""".gp-wrap{{padding:24px}}
.gp{{position:relative;width:{W}px;height:{H}px;border-radius:var(--radius-md);box-shadow:inset 0 0 0 1.5px var(--line-strong);overflow:hidden}}
.gp>div{{position:absolute;white-space:nowrap}}
.gp-c{{text-align:center}}
.gp-draw{{position:absolute;left:0;top:0}}
.pb{{stroke:var(--pen-blue)}}.pr{{stroke:var(--pen-red)}}.pi{{stroke:var(--ink)}}
.gp-tb{{position:absolute;left:0;right:0;top:0;height:48px;display:flex;align-items:center;gap:24px;padding:0 24px;background:var(--surface);border-bottom:var(--border-plate) solid var(--ink);color:var(--ink)}}
.gp-tb .gp-mark{{display:flex}}
.gp-field{{display:flex;align-items:baseline;gap:8px;margin-left:auto}}.gp-field+.gp-field{{margin-left:0}}
.gp-field .label{{color:var(--ink-muted)}}
.gp-field .hand-s{{min-width:72px;border-bottom:1.5px solid var(--line-strong);padding:0 4px}}"""
    readme = """# GridPaper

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
"""
    P.write("GridPaper", P.doc('<!-- @dsCard group="Surfaces" height=640 width=960 subtitle="Engineering pad, three pens" -->',
                               "GridPaper", body, style), readme)

# ------------------------------------------------------------ printable sheets
def sheet(name, w_mm, h_mm):
    """Printable pad page in mm. 4mm squares (≈12px at 3x), major every 4 (16mm)."""
    sq, maj, m = 4, 16, 8          # square, major, margin (mm)
    gw = int((w_mm - 2 * m) // maj) * maj; gh = int((h_mm - 2 * m - 16) // maj) * maj
    x0 = (w_mm - gw) / 2; y0 = m + 16 + (h_mm - 2 * m - 16 - gh) / 2
    lines = []
    for i in range(int(gw / sq) + 1):
        x = x0 + i * sq; major = i % 4 == 0
        lines.append(f'<line x1="{x:.2f}" y1="{y0:.2f}" x2="{x:.2f}" y2="{y0+gh:.2f}" class="{"M" if major else "m"}"/>')
    for j in range(int(gh / sq) + 1):
        y = y0 + j * sq; major = j % 4 == 0
        lines.append(f'<line x1="{x0:.2f}" y1="{y:.2f}" x2="{x0+gw:.2f}" y2="{y:.2f}" class="{"M" if major else "m"}"/>')
    # title block
    ty = m; th = 12
    k = 10 / B.MARK
    tb = [f'<rect x="{x0}" y="{ty}" width="{gw}" height="{th}" fill="none" stroke="#1F1F1F" stroke-width=".5"/>',
          f'<g transform="translate({x0+2} {ty+1}) scale({k:.5f})">{B.mark_group("light", ids=False)}</g>']
    tl = B.word("CSE · ENGINEERING PAD".replace("·", "-"), x0 + 15, ty + 4.7, 2.6, "#1F1F1F")[0]
    tb.append(tl)
    fields = [("PROJECT", 64), ("SHEET", 28), ("DATE", 32)]
    fx = x0 + gw
    for lab, fw in reversed(fields):
        fx -= fw
        tb.append(f'<line x1="{fx}" y1="{ty}" x2="{fx}" y2="{ty+th}" stroke="#1F1F1F" stroke-width=".5"/>')
        tb.append(f'<text x="{fx+2}" y="{ty+4}" font-family="JetBrains Mono, monospace" font-size="2.2" font-weight="600" letter-spacing=".25" fill="#5E5B54">{lab}</text>')
    foot = f'<text x="{x0}" y="{y0+gh+5}" font-family="JetBrains Mono, monospace" font-size="2.2" fill="#5E5B54" letter-spacing=".2">CTRL SHIFT ENGINEERING · BUILD CURIOUS THINGS. · 4 MM GRID</text>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_mm} {h_mm}" width="{w_mm}mm" height="{h_mm}mm">\n'
           f'<title>CSE engineering pad — {name}</title>\n'
           f'<style>.m{{stroke:#1F1F1F;stroke-opacity:.18;stroke-width:.15}}.M{{stroke:#1F1F1F;stroke-opacity:.45;stroke-width:.25}}</style>\n'
           f'<rect width="{w_mm}" height="{h_mm}" fill="#FAF9F6"/>\n' + "\n".join(lines) + "\n" + "\n".join(tb) + "\n" + foot + "\n</svg>\n")
    p = os.path.join(ROOT, "svg", f"cse-grid-pad-{name}.svg")
    open(p, "w").write(svg)
    return p

def pdfs(paths):
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page()
        for p, (w, h) in paths:
            pg.goto("file://" + p); pg.wait_for_timeout(300)
            o = p.replace("/svg/", "/print/").replace(".svg", ".pdf")
            os.makedirs(os.path.dirname(o), exist_ok=True)
            pg.pdf(path=o, width=f"{w}mm", height=f"{h}mm", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            out.append(o)
        b.close()
    return out

if __name__ == "__main__":
    preview()
    a = sheet("letter", 215.9, 279.4); b = sheet("a4", 210, 297)
    print(pdfs([(a, (215.9, 279.4)), (b, (210, 297))]))
