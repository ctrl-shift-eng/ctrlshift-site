"""
CSE brand asset generator.

Every production SVG in ../svg is generated from the constants below, so the
geometry stays mathematically consistent. Edit the constants, re-run:

    python3 src/build.py

Coordinates are in mark units (u). One module M = 12u.
"""
import math, os, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "svg")

# ---------------------------------------------------------------- geometry
M      = 12          # module
CELL   = 8 * M       # 96  cell size
GAP    = 1 * M       # 12  gutter between cells
MARK   = 2 * CELL + GAP   # 204 overall mark
R      = 20          # outer cell corner radius
T      = 1 * M       # 12  cutout thickness (ALL slots + prompt strokes)
RHO    = T / 2       # 6   terminal radius (slot ends, slot mouths, prompt caps)
SPINE  = 3 * M       # 36  solid spine left by every slot

# slot bands (y ranges inside a cell), all exactly T tall
UPPER  = (2 * M, 3 * M)          # 24-36
LOWER  = (5 * M, 6 * M)          # 60-72
CENTER = (CELL / 2 - T / 2, CELL / 2 + T / 2)   # 42-54 (C only: optical centre)

COLORS = {
    "cobalt":   "#2563EB",
    "charcoal": "#1F1F1F",
    "red":      "#FF3F00",
    "mustard":  "#F4C430",
    "ivory":    "#FAF9F6",
}

def f(n):
    s = f"{n:.3f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s

# ---------------------------------------------------------------- cell paths
def cell_path(ox, oy, right=(), left=(), s=CELL, r=R, rho=RHO):
    """Rounded square traced clockwise (y-down) with open slots.
    right / left: list of (y0, y1, depth_x) — slot from that edge whose rounded
    inner end reaches x = depth_x (cell-local)."""
    P = lambda x, y: f"{f(ox + x)} {f(oy + y)}"
    d = [f"M{P(r, 0)}", f"L{P(s - r, 0)}", f"A{f(r)} {f(r)} 0 0 1 {P(s, r)}"]
    for (y0, y1, dx) in sorted(right):
        d += [f"L{P(s, y0 - rho)}", f"A{f(rho)} {f(rho)} 0 0 1 {P(s - rho, y0)}",
              f"L{P(dx + T/2, y0)}", f"A{f(T/2)} {f(T/2)} 0 0 0 {P(dx + T/2, y1)}",
              f"L{P(s - rho, y1)}", f"A{f(rho)} {f(rho)} 0 0 1 {P(s, y1 + rho)}"]
    d += [f"L{P(s, s - r)}", f"A{f(r)} {f(r)} 0 0 1 {P(s - r, s)}",
          f"L{P(r, s)}", f"A{f(r)} {f(r)} 0 0 1 {P(0, s - r)}"]
    for (y0, y1, dx) in sorted(left, reverse=True):
        d += [f"L{P(0, y1 + rho)}", f"A{f(rho)} {f(rho)} 0 0 1 {P(rho, y1)}",
              f"L{P(dx - T/2, y1)}", f"A{f(T/2)} {f(T/2)} 0 0 0 {P(dx - T/2, y0)}",
              f"L{P(rho, y0)}", f"A{f(rho)} {f(rho)} 0 0 1 {P(0, y0 - rho)}"]
    d += [f"L{P(0, r)}", f"A{f(r)} {f(r)} 0 0 1 {P(r, 0)}", "Z"]
    return " ".join(d)

def rrect(ox, oy, x, y, w, h, r):
    P = lambda a, b: f"{f(ox + a)} {f(oy + b)}"
    return (f"M{P(x + r, y)} L{P(x + w - r, y)} A{f(r)} {f(r)} 0 0 1 {P(x + w, y + r)} "
            f"L{P(x + w, y + h - r)} A{f(r)} {f(r)} 0 0 1 {P(x + w - r, y + h)} "
            f"L{P(x + r, y + h)} A{f(r)} {f(r)} 0 0 1 {P(x, y + h - r)} "
            f"L{P(x, y + r)} A{f(r)} {f(r)} 0 0 1 {P(x + r, y)} Z")

# prompt glyph centrelines (cell-local). Stroke = T, round caps/joins.
CHEV_A, CHEV_P, CHEV_B = (24, 30), (42, 48), (24, 66)   # 45 degree arms
UNDER_Y, UNDER_X0, UNDER_X1 = 66, 54, 72                # sits on LOWER band

def chevron_outline(ox, oy):
    h = T / 2
    A, Pp, B = CHEV_A, CHEV_P, CHEV_B
    def unit(v):
        l = math.hypot(*v); return (v[0] / l, v[1] / l)
    d1 = unit((Pp[0] - A[0], Pp[1] - A[1])); d2 = unit((B[0] - Pp[0], B[1] - Pp[1]))
    n1 = (-d1[1], d1[0]); n2 = (-d2[1], d2[0])          # left normals (y-down)
    # outer side is the one pointing +x at the apex
    if n1[0] < 0: n1 = (-n1[0], -n1[1])
    if n2[0] < 0: n2 = (-n2[0], -n2[1])
    add = lambda p, n, k: (p[0] + n[0] * k, p[1] + n[1] * k)
    P = lambda p: f"{f(ox + p[0])} {f(oy + p[1])}"
    a_out, p_out1, p_out2, b_out = add(A, n1, h), add(Pp, n1, h), add(Pp, n2, h), add(B, n2, h)
    a_in, b_in = add(A, n1, -h), add(B, n2, -h)
    # inner miter: intersection of the two inner offset lines
    # line1: a_in + t*d1 ; line2: b_in - s*d2
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    rx, ry = b_in[0] - a_in[0], b_in[1] - a_in[1]
    t = (rx * (-d2[1]) - ry * (-d2[0])) / det
    miter = (a_in[0] + d1[0] * t, a_in[1] + d1[1] * t)
    return (f"M{P(a_out)} L{P(p_out1)} A{f(h)} {f(h)} 0 0 1 {P(p_out2)} L{P(b_out)} "
            f"A{f(h)} {f(h)} 0 0 1 {P(b_in)} L{P(miter)} L{P(a_in)} "
            f"A{f(h)} {f(h)} 0 0 1 {P(a_out)} Z")

def prompt_path(ox, oy):
    outer = cell_path(ox, oy)
    under = rrect(ox, oy, UNDER_X0 - T/2, UNDER_Y - T/2, UNDER_X1 - UNDER_X0 + T, T, T/2)
    return outer + " " + chevron_outline(ox, oy) + " " + under

def mark_paths(x=0, y=0):
    c2 = x + CELL + GAP; r2 = y + CELL + GAP
    return {
        "C": cell_path(x, y, right=[(CENTER[0], CENTER[1], SPINE)]),
        "P": prompt_path(c2, y),
        "S": cell_path(x, r2, right=[(UPPER[0], UPPER[1], SPINE)],
                               left=[(LOWER[0], LOWER[1], CELL - SPINE)]),
        "E": cell_path(c2, r2, right=[(UPPER[0], UPPER[1], SPINE),
                                       (LOWER[0], LOWER[1], SPINE)]),
    }

SCHEMES = {
    # name: fills for C, prompt, S, E
    "light":  ("cobalt", "charcoal", "red", "mustard"),
    "dark":   ("cobalt", "ivory",    "red", "mustard"),
    "mono-charcoal": ("charcoal",) * 4,
    "mono-ivory":    ("ivory",) * 4,
}

def mark_group(scheme="light", x=0, y=0, ids=True):
    cs = SCHEMES[scheme]; p = mark_paths(x, y)
    out = []
    for key, col, name in zip("CPSE", cs, ["c", "prompt", "s", "e"]):
        idattr = f' id="cse-{name}"' if ids else ""
        out.append(f'<path{idattr} fill="{COLORS[col]}" fill-rule="evenodd" d="{p[key]}"/>')
    return "\n  ".join(out)

def micro_group(scheme="light", x=0, y=0):
    cs = SCHEMES[scheme]; out = []
    for i, col in enumerate(cs):
        cx = x + (i % 2) * (CELL + GAP); cy = y + (i // 2) * (CELL + GAP)
        out.append(f'<path fill="{COLORS[col]}" d="{rrect(cx, cy, 0, 0, CELL, CELL, R)}"/>')
    return "\n  ".join(out)

# ---------------------------------------------------------------- wordmark
FONT = TTFont(os.path.join(ROOT, "fonts", "OpenCherry-Regular.otf"))
GS = FONT.getGlyphSet(); CMAP = FONT.getBestCmap(); HMTX = FONT["hmtx"]
CAP = FONT["OS/2"].sCapHeight      # 700
TRACK = 40                         # +40/1000 em tracking for caps lockups

def text_path(s, x, baseline, cap_h, track=TRACK):
    """Outline text so the cap height == cap_h units. Returns (path, width)."""
    k = cap_h / CAP; pen = SVGPathPen(GS); cur = 0; d = []
    for i, ch in enumerate(s):
        g = CMAP[ord(ch)]
        tp = TransformPen(pen, (k, 0, 0, -k, x + cur * k, baseline))
        GS[g].draw(tp)
        cur += HMTX[g][0] + (track if i < len(s) - 1 else 0)
    # trim right side bearing of last glyph for optical alignment
    last = CMAP[ord(s[-1])]; lsb_last = HMTX[last][1]
    width = cur * k
    return pen.getCommands(), width

def ink_bounds(s, cap_h, track=TRACK):
    """left/right ink offsets (relative to pen origin) for alignment."""
    from fontTools.pens.boundsPen import BoundsPen
    k = cap_h / CAP; bp = BoundsPen(GS); cur = 0
    for i, ch in enumerate(s):
        g = CMAP[ord(ch)]
        GS[g].draw(TransformPen(bp, (1, 0, 0, 1, cur, 0)))
        cur += HMTX[g][0] + (track if i < len(s) - 1 else 0)
    xmin, ymin, xmax, ymax = bp.bounds
    return xmin * k, xmax * k

def word(s, x_ink, cap_top, cap_h, fill):
    """Place text so its INK starts at x_ink and cap top at cap_top."""
    l, r = ink_bounds(s, cap_h)
    d, _ = text_path(s, x_ink - l, cap_top + cap_h, cap_h)
    return f'<path fill="{fill}" d="{d}"/>', r - l

# ---------------------------------------------------------------- lockups
def svg(w, h, body, title, pad=0, bg=None):
    vb = f"{f(-pad)} {f(-pad)} {f(w + 2 * pad)} {f(h + 2 * pad)}"
    bgr = f'<rect x="{f(-pad)}" y="{f(-pad)}" width="{f(w + 2*pad)}" height="{f(h + 2*pad)}" fill="{bg}"/>\n  ' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
            f'width="{f(w + 2*pad)}" height="{f(h + 2*pad)}" role="img" aria-label="{title}">\n'
            f'  <title>{title}</title>\n  {bgr}{body}\n</svg>\n')

LINE1, LINE2 = "CTRL SHIFT", "ENGINEERING"
WM_CAP = 4 * M            # 48: wordmark cap height = arm band height
CLEAR = 3 * M             # 36: mark-to-type gap

def text_fill(scheme):
    return COLORS["ivory"] if scheme in ("dark", "mono-ivory") else COLORS["charcoal"]

def horizontal(scheme):
    # two lines, caps sit on the same 24..72 band inside each cell row
    x0 = MARK + CLEAR; tf = text_fill(scheme)
    a, w1 = word(LINE1, x0, 2 * M, WM_CAP, tf)
    b, w2 = word(LINE2, x0, CELL + GAP + 2 * M, WM_CAP, tf)
    W = x0 + max(w1, w2)
    return W, MARK, mark_group(scheme) + "\n  " + a + "\n  " + b

def stacked(scheme):
    # rule: the longer line (ENGINEERING) spans exactly the mark width
    tf = text_fill(scheme)
    _, ref = word(LINE2, 0, 0, 100, tf); cap = 100 * MARK / ref
    _, w1 = word(LINE1, 0, 0, cap, tf); W = MARK
    y1 = MARK + 2 * M; y2 = y1 + cap * 1.5
    a, _ = word(LINE1, (W - w1) / 2, y1, cap, tf)
    b, _ = word(LINE2, 0, y2, cap, tf)
    return W, y2 + cap, mark_group(scheme) + "\n  " + a + "\n  " + b

def compact(scheme):
    # mark + single-line name; cap height = 1/3 of mark, optically centred
    tf = text_fill(scheme); cap = MARK / 3 - 4
    x0 = MARK + CLEAR
    a, w = word(f"{LINE1} {LINE2}", x0, (MARK - cap) / 2, cap, tf)
    return x0 + w, MARK, mark_group(scheme) + "\n  " + a

def wordmark_only(scheme):
    tf = text_fill(scheme)
    a, w = word("CSE", 0, 0, CELL, tf)
    return w, CELL, a

def write(name, content):
    with open(os.path.join(OUT, name), "w") as fh: fh.write(content)

def build():
    os.makedirs(OUT, exist_ok=True)
    for sc in SCHEMES:
        write(f"cse-mark-{sc}.svg", svg(MARK, MARK, mark_group(sc), "Ctrl Shift Engineering"))
        for fn, nm in [(horizontal, "horizontal"), (stacked, "stacked"), (compact, "compact")]:
            w, h, body = fn(sc)
            write(f"cse-lockup-{nm}-{sc}.svg", svg(w, h, body, "Ctrl Shift Engineering"))
    for sc in ("light", "dark"):
        write(f"cse-micro-{sc}.svg", svg(MARK, MARK, micro_group(sc), "CSE"))
    # app icon: mark on ivory / charcoal tile, 1024 grid
    for sc, bg in (("light", "ivory"), ("dark", "charcoal")):
        tile = 288; inset = (tile - MARK) / 2
        body = (f'<path fill="{COLORS[bg]}" d="{rrect(0,0,0,0,tile,tile,64)}"/>\n  '
                + mark_group(sc, inset, inset, ids=False))
        write(f"cse-appicon-{sc}.svg", svg(tile, tile, body, "CSE"))
    # favicon = micro mark on transparent
    write("favicon.svg", svg(MARK, MARK, micro_group("light"), "CSE"))
    # construction drawing
    write("cse-construction.svg", construction())
    spec = dict(module=M, cell=CELL, gap=GAP, mark=MARK, corner_radius=R,
                cutout=T, terminal_radius=RHO, spine=SPINE,
                upper_band=UPPER, lower_band=LOWER, c_band=CENTER,
                chevron=[CHEV_A, CHEV_P, CHEV_B], underscore=[UNDER_X0, UNDER_X1, UNDER_Y],
                wordmark_cap=WM_CAP, wordmark_tracking=TRACK, clearance=CLEAR)
    with open(os.path.join(ROOT, "tokens", "mark-geometry.json"), "w") as fh:
        json.dump(spec, fh, indent=2)

def construction():
    g = []
    pad = 2 * M; W = MARK
    blue = "#2563EB"
    # module grid
    for i in range(0, MARK + 1, M):
        g.append(f'<line x1="{i}" y1="{-pad}" x2="{i}" y2="{MARK+pad}" stroke="#1F1F1F" stroke-opacity=".08" stroke-width=".5"/>')
        g.append(f'<line x1="{-pad}" y1="{i}" x2="{MARK+pad}" y2="{i}" stroke="#1F1F1F" stroke-opacity=".08" stroke-width=".5"/>')
    body = "\n  ".join(g) + "\n  " + mark_group("light", ids=False).replace('fill="', 'fill-opacity=".9" fill="')
    # band guides
    guides = []
    for row in (0, CELL + GAP):
        for (a, b) in (UPPER, LOWER):
            for yy in (a, b):
                guides.append(f'<line x1="{-pad}" y1="{row+yy}" x2="{MARK+pad}" y2="{row+yy}" stroke="{blue}" stroke-width=".6" stroke-dasharray="2 2"/>')
    for xx in (SPINE, CELL - SPINE, CELL + GAP + SPINE):
        guides.append(f'<line x1="{xx}" y1="{-pad}" x2="{xx}" y2="{MARK+pad}" stroke="#FF3F00" stroke-width=".6" stroke-dasharray="2 2"/>')
    return svg(MARK, MARK, body + "\n  " + "\n  ".join(guides), "CSE construction grid", pad=pad, bg="#FAF9F6")

if __name__ == "__main__":
    build()
    print("built", len(os.listdir(OUT)), "svgs")
