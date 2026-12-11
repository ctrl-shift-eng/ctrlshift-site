"""Generates the design-system preview cards (ds/project/components/*/preview.html)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = os.path.join(ROOT, "ds", "project", "components")
A = json.load(open(os.path.join(ROOT, "ds", "assets.json")))
blob = lambda n: f"/_blob/{A[n]}"

def mark(x=0, y=0, cls="cse-mark", prompt="var(--mark-prompt)", size=None, mono=None):
    p = B.mark_paths()
    fills = [("C", "var(--cobalt)"), ("P", prompt), ("S", "var(--red-orange)"), ("E", "var(--mustard)")]
    if mono: fills = [(k, mono) for k, _ in fills]
    body = "".join(f'<path fill="{col}" fill-rule="evenodd" d="{p[k]}"/>' for k, col in fills)
    wh = f' width="{size}" height="{size}"' if size else ""
    return f'<svg class="{cls}" viewBox="0 0 {B.MARK} {B.MARK}"{wh} role="img" aria-label="Ctrl Shift Engineering">{body}</svg>'

def mark_g(x, y, s, prompt="var(--mark-prompt)", mono=None):
    """mark as <g> inside a bigger SVG, top-left at x,y, side s."""
    k = s / B.MARK; p = B.mark_paths()
    fills = [("C", "var(--cobalt)"), ("P", prompt), ("S", "var(--red-orange)"), ("E", "var(--mustard)")]
    if mono: fills = [(kk, mono) for kk, _ in fills]
    body = "".join(f'<path fill="{col}" fill-rule="evenodd" d="{p[kk]}"/>' for kk, col in fills)
    return f'<g transform="translate({x} {y}) scale({k:.5f})">{body}</g>'

def doc(marker, title, body, style=""):
    return f"""{marker}
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>{title}</title>
<style>
html,body{{margin:0}}
body{{background:var(--surface);color:var(--ink);font-family:var(--font-sans);}}
{style}
</style>
</head>
<body>
{body}
</body>
</html>
"""

def write(comp, html, readme=None):
    d = os.path.join(DS, comp); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "preview.html"), "w").write(html)
    if readme: open(os.path.join(d, "README.md"), "w").write(readme)

# ------------------------------------------------------------------ Logo
def logo():
    body = f"""
<div class="cse-stage">
  <div class="tile light"><img src="{blob('cse-lockup-horizontal-light.svg')}" alt="Ctrl Shift Engineering horizontal lockup" style="height:72px"></div>
  <div class="tile dark"><img src="{blob('cse-lockup-horizontal-dark.svg')}" alt="Ctrl Shift Engineering horizontal lockup, dark" style="height:72px"></div>
  <div class="tile light"><img src="{blob('cse-lockup-stacked-light.svg')}" alt="Stacked lockup" style="height:150px"></div>
  <div class="tile dark"><img src="{blob('cse-lockup-compact-dark.svg')}" alt="Compact lockup, dark" style="height:40px"></div>
  <div class="tile light row">
    <img src="{blob('cse-mark-light.svg')}" alt="" style="height:96px">
    <img src="{blob('cse-mark-light.svg')}" alt="" style="height:48px">
    <img src="{blob('cse-mark-light.svg')}" alt="" style="height:32px">
    <img src="{blob('cse-micro-light.svg')}" alt="" style="height:16px">
  </div>
  <div class="tile cobalt row">
    <img src="{blob('cse-mark-mono-ivory.svg')}" alt="" style="height:72px">
    <img src="{blob('cse-lockup-compact-mono-ivory.svg')}" alt="" style="height:32px">
  </div>
</div>"""
    style = """.cse-stage{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px}
.tile{border-radius:var(--radius-lg);padding:36px;display:flex;align-items:center;justify-content:center;min-height:120px}
.tile.light{background:var(--ivory);box-shadow:inset 0 0 0 1px #D9D5CA}.tile.dark{background:var(--charcoal)}.tile.cobalt{background:var(--cobalt)}
.row{gap:36px;align-items:flex-end}"""
    readme = """# Logo

The CSE identity: a 2×2 mark (C · prompt · S · E) and three lockups with the Open Cherry wordmark.

**Use**
- Use the files under Assets › Logos as-is; never retype the wordmark or redraw the mark.
- Light grounds (`surface` light, `ivory`, `surface-2`): `cse-*-light.svg`. Dark grounds (`charcoal`, photos darker than 50%): `cse-*-dark.svg`, where the prompt cell turns `ivory`.
- On a brand-colour field (cobalt, red-orange) use `mono-ivory`; on mustard use `mono-charcoal`.
- Horizontal lockup is the default. Stacked for square and portrait formats; compact for headers under 48px tall.
- Clear space: one cell gap (12u, i.e. 6% of mark height) is the absolute minimum; prefer 36u (3 modules) on every side.
- Minimum sizes: full mark 32px / 10mm; below that use `cse-micro` (plain four tiles). Horizontal lockup 120px / 30mm wide.

**Don't**
- Recolour cells, reorder them, or swap the prompt for another glyph.
- Add outlines, shadows, bevels or gradients; rotate; or put the mark in a container other than an app-icon tile.
- Set the full-colour mark on red-orange, mustard or busy photos.
"""
    write("Logo", doc('<!-- @dsCard group="Identity" height=640 subtitle="Lockups, light/dark, sizes" -->', "Logo", body, style), readme)

# ------------------------------------------------------------------ Button
def button():
    body = """
<div class="wrap">
  <button class="cse-btn cse-btn-primary">Start build</button>
  <button class="cse-btn">View docs</button>
  <button class="cse-btn cse-btn-signal">Abort launch</button>
  <button class="cse-btn cse-btn-primary is-focus">Focused</button>
  <button class="cse-btn" disabled>Disabled</button>
</div>"""
    style = ".wrap{display:flex;gap:12px;flex-wrap:wrap;padding:24px;align-items:center}"
    readme = """# Button

Flat, single-colour buttons with a rounded-rect silhouette taken from the mark's cells.

- Consumer provides the label (verb first, sentence case, ≤3 words) and the variant class.
- `cse-btn-primary`: `accent` fill, `on-accent` text. One per view.
- `cse-btn` (default): `surface` fill, `line-strong` border, `ink` text.
- `cse-btn-signal`: `signal` fill with `on-signal` (charcoal) text — destructive or irreversible actions only. Never ivory text on red-orange.
- Focus: 2px solid `focus` ring at 2px offset. Disabled: 40% opacity, no hover.
- Text style `body-strong`; height 40px; padding `space-3` × `space-6`; radius `radius-md`.
"""
    write("Button", doc('<!-- @dsCard group="Interface" height=96 -->', "Button", body, style), readme)

# ------------------------------------------------------------------ Tag
def tag():
    body = """
<div class="wrap">
  <span class="cse-tag cse-tag-accent">Shipped</span>
  <span class="cse-tag cse-tag-highlight">In test</span>
  <span class="cse-tag cse-tag-signal">Blocked</span>
  <span class="cse-tag">Draft</span>
  <span class="cse-tag cse-tag-outline">v2.4.0</span>
</div>"""
    readme = """# Tag

Mono uppercase status labels, the size of a hardware decal.

- Consumer provides one short word or a version string.
- Variants: `cse-tag-accent` (shipped / live), `cse-tag-highlight` (in progress / test), `cse-tag-signal` (blocked / error), default `surface-2` (draft / neutral), `cse-tag-outline` (metadata).
- Status is always carried by the word, never by colour alone.
- Text style `label`; radius `radius-sm`; padding `space-1` × `space-2`.
"""
    write("Tag", doc('<!-- @dsCard group="Interface" height=72 -->', "Tag", body, ".wrap{display:flex;gap:8px;flex-wrap:wrap;padding:24px}"), readme)

# ------------------------------------------------------------------ DataPlate
def dataplate():
    body = f"""
<div class="wrap">
<div class="cse-plate">
  <div class="cse-plate-head">
    {mark(size=40)}
    <div><div class="cse-plate-title">Workbench</div><div class="label muted">Developer toolkit</div></div>
    <span class="cse-tag cse-tag-accent" style="margin-left:auto">Flight ready</span>
  </div>
  <dl class="cse-plate-grid">
    <div><dt>Model</dt><dd>CSE-WB-01</dd></div>
    <div><dt>Revision</dt><dd>A.3</dd></div>
    <div><dt>Build</dt><dd>2026.10.12</dd></div>
    <div><dt>Runtime</dt><dd>macOS · Win · Linux</dd></div>
  </dl>
  <div class="cse-hazard" aria-hidden="true"></div>
  <div class="cse-plate-foot caption">Ctrl Shift Engineering · Build Curious Things.</div>
</div>
</div>"""
    readme = """# DataPlate

A NASA-style nameplate for product metadata: about pages, docs headers, release notes, physical labels.

- Consumer provides: mark (or product mark), product name, a one-line descriptor, 2–6 key/value specs, optional status `Tag`.
- `border-plate` in `ink` on `surface`; specs in a `surface-2` grid with `label` keys and `code` values.
- The hazard band (`highlight` / `ink` stripes at 45°) is optional and appears at most once per screen.
- Keep values short and literal: numbers, codes, platforms. No marketing copy inside the plate.
"""
    style = ".wrap{padding:24px;max-width:520px}.muted{color:var(--ink-muted)}"
    write("DataPlate", doc('<!-- @dsCard group="Interface" height=300 -->', "DataPlate", body, style), readme)

# ------------------------------------------------------------------ Keycaps
def keycaps():
    keys = [
        ("CTRL", "cobalt", "ivory", 1.5), ("SHIFT", "red-orange", "charcoal", 2.25),
        (">_", "charcoal", "ivory", 1), ("C", "ivory", "charcoal", 1), ("S", "ivory", "charcoal", 1),
        ("E", "ivory", "charcoal", 1), ("ENTER", "mustard", "charcoal", 2),
    ]
    U = 64; GAP = 6; x = 0; parts = []
    for lab, fill, ink, w in keys:
        W = w * U - GAP; H = U - GAP
        parts.append(
            f'<g transform="translate({x} 0)">'
            f'<rect width="{W}" height="{H}" rx="10" fill="var(--{fill})"/>'
            f'<rect width="{W}" height="{H}" rx="10" fill="#000" fill-opacity=".18"/>'
            f'<rect x="6" y="3" width="{W-12}" height="{H-14}" rx="8" fill="var(--{fill})"/>'
            f'<text x="12" y="24" fill="var(--{ink})" style="font-family:var(--font-display)" font-size="{14 if len(lab)>2 else 20}" letter-spacing=".04em">{lab}</text>'
            f'</g>')
        x += w * U
    svg = f'<svg viewBox="-4 -4 {x+8} {U+8}" width="100%" role="img" aria-label="Keycap set">{"".join(parts)}</svg>'
    readme = """# Keycaps

Physical keycap legends: the brand's origin story (Open Cherry is a Cherry-profile legend face) and the main merch line.

- Legends are top-left aligned, `display` family, uppercase modifiers at 14px-equivalent, single glyphs at 20px.
- Modifier colourway: CTRL `cobalt`, SHIFT `red-orange`, the `>_` key `charcoal`, ENTER `mustard`; alphas `ivory` with `charcoal` legends.
- Legend ink follows the `on-*` pairs (ivory on cobalt/charcoal, charcoal on red-orange/mustard).
- Production: dye-sub or doubleshot ABS; flat colours only, matched to the approved hex values (supply Pantone matches from the print vendor and record them in tokens before ordering).
"""
    write("Keycaps", doc('<!-- @dsCard group="Applications" height=150 -->', "Keycaps",
                         f'<div style="padding:24px">{svg}</div>'), readme)

# ------------------------------------------------------------------ Splash
def splash():
    segs = "".join(f'<span style="background:var(--{c})"></span>' for c in ("cobalt", "ivory", "red-orange", "mustard"))
    body = f"""
<div class="splash">
  <div class="sp-top label">CSE-WB-01 <span>v2.4.0</span></div>
  <div class="sp-center">
    {mark(prompt="var(--ivory)", size=112)}
    <div class="sp-name">Workbench</div>
    <div class="sp-sub caption">A Ctrl Shift Engineering product</div>
  </div>
  <div class="sp-bar">{segs}</div>
  <div class="sp-status code">&gt; loading toolchain… 62%</div>
</div>"""
    style = """.splash{background:var(--charcoal);color:var(--ivory);aspect-ratio:16/10;border-radius:var(--radius-lg);margin:24px;position:relative;overflow:hidden;display:flex;flex-direction:column}
.sp-top{display:flex;justify-content:space-between;padding:24px 32px;color:#A8A49A}
.sp-center{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px}
.sp-name{font-family:var(--font-display);font-size:56px;line-height:1;letter-spacing:.02em}
.sp-sub{color:#A8A49A}
.sp-bar{display:flex;gap:6px;margin:0 32px;height:8px}
.sp-bar span{flex:1;border-radius:4px}.sp-bar span:nth-child(4){opacity:.25}
.sp-status{padding:16px 32px 28px;color:#A8A49A}"""
    readme = """# SplashScreen

Desktop app launch screen for a product with CSE endorsement.

- Always `charcoal` ground (independent of theme) with the dark mark (`ivory` prompt).
- Product name in `display` at 56px; endorsement line in `caption`: "A Ctrl Shift Engineering product".
- The progress bar is four rounded segments in mark order (cobalt, ivory, red-orange, mustard); unfinished segments drop to 25% opacity.
- Version and model code in `label` top corners; live status in `code`, prefixed with `>`.
- A product with its own identity swaps the mark for its own icon and keeps only the endorsement line and segment bar.
"""
    write("SplashScreen", doc('<!-- @dsCard group="Applications" height=560 width=900 -->', "SplashScreen", body, style), readme)

# ------------------------------------------------------------------ Business card
def businesscard():
    q = "".join(f'<div style="background:var(--{c})"></div>' for c in ("cobalt", "charcoal", "red-orange", "mustard"))
    body = f"""
<div class="cards">
  <div class="card front">
    <img src="{blob('cse-lockup-compact-light.svg')}" alt="Ctrl Shift Engineering" style="height:22px">
    <div class="who"><div class="nm">First Lastname</div><div class="label role">Principal Engineer</div></div>
    <div class="contact code">name@ctrlshift.example<br>+1 000 000 0000</div>
    <div class="strip" aria-hidden="true">{"".join(f'<i style="background:var(--{c})"></i>' for c in ("cobalt","charcoal","red-orange","mustard"))}</div>
  </div>
  <div class="card back"><div class="quad">{q}</div><div class="tag">Build Curious Things.</div></div>
</div>"""
    style = """.cards{display:flex;gap:24px;padding:24px;flex-wrap:wrap}
.card{width:350px;aspect-ratio:3.5/2;border-radius:12px;position:relative;overflow:hidden;box-sizing:border-box}
.front{background:var(--ivory);color:var(--charcoal);padding:22px 24px;box-shadow:inset 0 0 0 1px #D9D5CA}
.front .who{position:absolute;left:24px;top:78px}.nm{font-family:var(--font-display);font-size:22px;letter-spacing:.02em}
.role{color:#5E5B54;margin-top:4px}
.contact{position:absolute;left:24px;bottom:20px;font-size:11px;line-height:16px}
.strip{position:absolute;right:0;top:0;bottom:0;width:12px;display:flex;flex-direction:column}.strip i{flex:1}
.back{background:var(--charcoal)}
.quad{position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:6px;padding:6px}.quad div{border-radius:8px}
.back .tag{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:var(--ivory);color:var(--charcoal);font-family:var(--font-display);font-size:16px;padding:8px 14px;border-radius:999px;white-space:nowrap}"""
    readme = """# BusinessCard

Standard 3.5 × 2 in (89 × 51 mm) card; uncoated ivory stock or painted edge.

- Front: compact lockup top-left; name in `display` 22pt-equivalent; role in `label`; contact in `code`. A four-colour edge strip on the right in mark order.
- Back: the four colours as quadrant tiles separated by a charcoal 12u gutter, with the tagline on an ivory pill.
- Consumer provides name, role, email and phone. Never more than four contact lines.
- Print: 1 mm bleed on the back; match flat colours to the approved hex values via a vendor Pantone drawdown.
"""
    write("BusinessCard", doc('<!-- @dsCard group="Applications" height=260 -->', "BusinessCard", body, style), readme)

# ------------------------------------------------------------------ Livery
def livery():
    W, H = 900, 380
    svg = f"""<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Service van livery">
<!-- body -->
<path d="M40 70 Q40 50 60 50 H640 Q660 50 668 66 L700 140 H790 Q820 140 836 168 L860 214 Q868 230 868 248 V300 Q868 316 852 316 H56 Q40 316 40 300 Z" fill="var(--ivory)" stroke="#1F1F1F" stroke-width="3"/>
<!-- cab window -->
<path d="M700 150 H784 Q800 150 810 168 L834 214 H700 Z" fill="#1F1F1F"/>
<!-- stripe band -->
<rect x="40" y="232" width="828" height="20" fill="var(--red-orange)"/>
<rect x="40" y="256" width="828" height="8" fill="var(--mustard)"/>
<rect x="40" y="268" width="828" height="8" fill="var(--cobalt)"/>
<!-- door line -->
<path d="M690 140 V316" stroke="#1F1F1F" stroke-width="2"/>
{mark_g(76, 84, 120)}
<text x="216" y="132" style="font-family:var(--font-display)" font-size="46" fill="#1F1F1F" letter-spacing="2">CTRL SHIFT</text>
<text x="216" y="190" style="font-family:var(--font-display)" font-size="46" fill="#1F1F1F" letter-spacing="2">ENGINEERING</text>
<text x="470" y="86" style="font-family:var(--font-mono);font-weight:600" font-size="14" fill="#1F1F1F" letter-spacing="2">UNIT CSE-01</text>
<!-- wheels -->
<circle cx="180" cy="316" r="44" fill="#1F1F1F"/><circle cx="180" cy="316" r="18" fill="#8C877C"/>
<circle cx="740" cy="316" r="44" fill="#1F1F1F"/><circle cx="740" cy="316" r="18" fill="#8C877C"/>
<line x1="0" y1="362" x2="{W}" y2="362" stroke="#8C877C" stroke-width="2"/>
</svg>"""
    readme = """# Livery

NASA-inspired industrial vehicle livery: ivory body, a single horizontal stripe set, the horizontal lockup big on the side.

- Body `ivory` (closest automotive white matched to #FAF9F6); stripe set at the wheel-arch line in fixed order: `red-orange` (thick, 2.5 units), `mustard` (1), `cobalt` (1), separated by 0.5-unit ivory gaps.
- Horizontal lockup on both sides, left-aligned to the front of the cargo area, cap height ≈ 1/6 of body height. Never across a door seam.
- Unit number in `label` (JetBrains Mono SemiBold, tracked) near the roofline.
- The same stripe set wraps hardware cases, shipping crates and booth walls.
"""
    write("Livery", doc('<!-- @dsCard group="Applications" height=420 -->', "Livery",
                        f'<div style="padding:24px;background:var(--surface-2)">{svg}</div>'), readme)

# ------------------------------------------------------------------ Product box
def productbox():
    body = f"""
<div class="wrap">
<div class="box">
  <div class="bands" aria-hidden="true"><i style="background:var(--cobalt)"></i><i style="background:var(--charcoal)"></i><i style="background:var(--red-orange)"></i><i style="background:var(--mustard)"></i></div>
  <div class="eyebrow label">Developer tools · Vol. 1</div>
  <div class="title">Work<br>bench</div>
  <div class="desc">A toolkit for building curious things. Profilers, scaffolds and a very friendly terminal.</div>
  <dl class="specs code"><div><dt>PLATFORM</dt><dd>macOS · Windows · Linux</dd></div><div><dt>MODEL</dt><dd>CSE-WB-01</dd></div><div><dt>MEDIA</dt><dd>Download + USB key</dd></div></dl>
  <div class="foot"><img src="{blob('cse-lockup-compact-light.svg')}" alt="Ctrl Shift Engineering" style="height:18px"><span class="label">Rev A</span></div>
</div>
</div>"""
    style = """.wrap{padding:24px;display:flex;justify-content:center;background:var(--surface-2)}
.box{width:360px;aspect-ratio:3/4;background:var(--ivory);color:var(--charcoal);border:2px solid var(--charcoal);border-radius:6px;position:relative;padding:28px;box-sizing:border-box;display:flex;flex-direction:column}
.bands{position:absolute;left:0;right:0;top:0;height:36px;display:flex}.bands i{flex:1}
.eyebrow{margin-top:44px;color:#5E5B54}
.title{font-family:var(--font-display);font-size:76px;line-height:.92;letter-spacing:.01em;margin-top:12px}
.desc{font-size:14px;line-height:20px;margin-top:16px;max-width:260px}
.specs{margin:auto 0 16px;font-size:11px;line-height:16px;border-top:2px solid var(--charcoal);padding-top:10px}
.specs div{display:flex;gap:12px}.specs dt{width:72px;color:#5E5B54}.specs dd{margin:0}
.foot{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #D9D5CA;padding-top:12px}"""
    readme = """# ProductBox

Retail box / manual cover in the 1978-software-box tradition.

- Top band: four equal colour bars in mark order, height = 1/10 of box height.
- Product name in `display`, as large as the face allows (≥ 20% of box width per line); eyebrow `label`; one-sentence description in `body-s`.
- Spec block in `code` above a 2px `ink` rule; keys in `ink-muted`.
- CSE endorsement: compact lockup bottom-left at ≤ 50% of box width. A product with its own identity keeps this footer unchanged.
- Manuals reuse the same cover, inner pages in `body` / `caption` on ivory with a 12-column grid.
"""
    write("ProductBox", doc('<!-- @dsCard group="Applications" height=540 -->', "ProductBox", body, style), readme)

# ------------------------------------------------------------------ GitHub social banner
def github():
    body = f"""
<div class="wrap"><div class="gh">
  <div class="gh-top">{mark(size=72)}<span class="label">github.com/ctrlshift</span></div>
  <div class="gh-repo code">ctrlshift/<b>workbench</b></div>
  <div class="gh-desc">Profilers, scaffolds and a very friendly terminal for building curious things.</div>
  <div class="gh-meta"><span class="cse-tag cse-tag-accent">Rust</span><span class="cse-tag cse-tag-outline">MIT</span><span class="cse-tag cse-tag-highlight">v2.4.0</span></div>
  <div class="gh-bar" aria-hidden="true"><i style="background:var(--cobalt)"></i><i style="background:var(--mark-prompt)"></i><i style="background:var(--red-orange)"></i><i style="background:var(--mustard)"></i></div>
</div></div>"""
    style = """.wrap{padding:24px}
.gh{aspect-ratio:2/1;background:var(--surface);border:1.5px solid var(--line);border-radius:var(--radius-lg);position:relative;overflow:hidden;padding:44px 48px;box-sizing:border-box}
.gh-top{display:flex;justify-content:space-between;align-items:flex-start;color:var(--ink-muted)}
.gh-repo{font-size:40px;line-height:48px;margin-top:40px;color:var(--ink-muted)}.gh-repo b{color:var(--ink);font-weight:600}
.gh-desc{font-size:20px;line-height:28px;margin-top:12px;max-width:620px}
.gh-meta{display:flex;gap:8px;margin-top:24px}
.gh-bar{position:absolute;left:0;right:0;bottom:0;height:16px;display:flex}.gh-bar i{flex:1}"""
    readme = """# GitHubBanner

Repository social preview (1280 × 640) and README header. Org avatar = `cse-appicon-light`.

- Mark top-left at 72px-equivalent; org URL in `label` top-right.
- Repo slug in `code` at 40px: owner `ink-muted`, repo name `ink` SemiBold. One-line description in `body-l` scaled to 20px+.
- Up to three `Tag`s: language (accent), license (outline), latest version (highlight).
- Four-colour bar bleeds along the bottom edge, 1/40 of the height.
- Follows the theme: light on `surface`/ivory by default; a dark export swaps to charcoal and the dark mark.
"""
    write("GitHubBanner", doc('<!-- @dsCard group="Applications" height=520 width=960 -->', "GitHubBanner", body, style), readme)

# ------------------------------------------------------------------ Cover
def cover():
    # blocks right of x=480; grid pitch 12 (space-3); tiles 96 (space-24) with radius-cell
    body = f"""
<div class="cover">
<div class="art" aria-hidden="true">
<svg viewBox="0 0 480 288" width="480" height="288">
<!--
  blocks      cobalt 204x204 (two cells merged, the primary) · mark-prompt 96x96 · red-orange 96x204 bled off the bottom · mustard 204x96 bled off the right — ~38% of 960x288
  arrangement flush modular grid on the mark's own pitch: 96 cells (space-24), 12 gutters (space-3), blocks bleeding off the right and bottom edges
  pattern     slot cutouts, from "internal cutouts of identical thickness": 12-tall (space-3) pills cut from blocks in the ground colour, open to one edge like the C/S/E slots, 9 units
  scales      sides in space-24 + space-3 multiples; gutters space-3; slot height space-3; corners radius-lg (20) and radius-pill
-->
<rect class="cob" x="36" y="36" width="204" height="204" rx="20"/>
<rect class="prm" x="252" y="36" width="96" height="96" rx="20"/>
<rect class="red" x="252" y="144" width="96" height="204" rx="20"/>
<rect class="mus" x="360" y="36" width="204" height="96" rx="20"/>
<rect class="mus" x="360" y="144" width="96" height="96" rx="20"/>
<rect class="g pill" x="132" y="96" width="120" height="12" rx="6"/>
<rect class="g pill" x="132" y="132" width="120" height="12" rx="6"/>
<rect class="g pill" x="132" y="168" width="120" height="12" rx="6"/>
<rect class="g pill" x="288" y="180" width="72" height="12" rx="6"/>
<rect class="g pill" x="240" y="216" width="72" height="12" rx="6"/>
<rect class="g pill" x="396" y="72" width="96" height="12" rx="6"/>
<rect class="g pill" x="396" y="96" width="96" height="12" rx="6"/>
<rect class="g pill" x="384" y="174" width="84" height="12" rx="6"/>
<rect class="g pill" x="384" y="198" width="84" height="12" rx="6"/>
</svg>
</div>
<div class="words">
  <h1 class="name">Ctrl Shift<br>Engineering</h1>
  <p class="tag">Build Curious Things.</p>
</div>
</div>"""
    style = """html,body{height:100%}body{overflow:hidden}
.cover{position:relative;height:288px;overflow:hidden}
.art{position:absolute;top:0;left:480px;width:480px;height:288px;overflow:hidden}
.art svg{display:block}
.cob{fill:var(--cobalt)}.prm{fill:var(--mark-prompt)}.red{fill:var(--red-orange)}.mus{fill:var(--mustard)}.g{fill:var(--surface)}
.words{position:absolute;left:var(--space-12);bottom:var(--space-9);max-width:440px}
.name{margin:0;font-family:var(--font-display);font-weight:400;font-size:80px;line-height:.95;color:var(--ink)}
.tag{margin:var(--space-3) 0 0 2px;font-size:14px;line-height:20px;color:var(--ink-muted)}"""
    html = doc('<!-- @dsCard height=288 -->', "Ctrl Shift Engineering", body, style)
    write("Cover", html)

if __name__ == "__main__":
    for fn in (logo, button, tag, dataplate, keycaps, splash, businesscard, livery, productbox, github, cover):
        fn()
    print("previews ok")
