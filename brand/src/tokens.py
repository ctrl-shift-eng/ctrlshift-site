"""Single source for CSE design tokens.
Writes tokens/tokens.json (list form), tokens/tokens.css (CSS variables, light + dark),
and the design-system copy at ds/project/tokens.json.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

THEMES = [{"id": "light", "name": "Light"}, {"id": "dark", "name": "Dark"}]

def c(name, light, dark=None, usage=""):
    return {"name": name, "value": {"light": light, "dark": dark or light}, "usage": usage}

COLOR = [
    # --- approved brand palette (fixed in every theme) ---
    c("cobalt", "#2563EB", usage="Approved. The C cell; primary accent; primary-button fill. Ivory text on it 4.91:1. As text on ivory 4.91:1; on charcoal only 3.19:1, so use accent-ink in dark."),
    c("charcoal", "#1F1F1F", usage="Approved. The prompt cell (light); all typography on ivory (15.66:1); the dark-theme ground."),
    c("red-orange", "#FF3F00", usage="Approved. The S cell; expressive accent and signal fills. Charcoal text on it 4.68:1. As small text on ivory only 3.34:1: use signal-ink."),
    c("mustard", "#F4C430", usage="Approved. The E cell; playful accent fills, highlights, hazard bands. Never text on ivory (1.56:1); charcoal text on it 10.04:1."),
    c("ivory", "#FAF9F6", usage="Approved. Primary background; dominates most compositions. The prompt cell in dark contexts."),
    # --- semantic roles (derived; values not in the approved five are proposals) ---
    c("surface", "{ivory}", "{charcoal}", "Page and canvas ground."),
    c("surface-2", "#EFECE4", "#2A2A28", "Derived. Sunken panels, table stripes, code blocks, keycap tops."),
    c("line", "#D9D5CA", "#3A3936", "Derived. Decorative hairlines and dividers only (not control borders)."),
    c("line-strong", "#8C877C", "#77736A", "Derived. Control borders and meaningful rules: 3.4:1 on surface, 3.03:1 on surface-2 (light); 3.49 / 3.04 (dark)."),
    c("ink", "{charcoal}", "{ivory}", "Text and icons on surface and surface-2 (15.66:1 / 13.66:1 or better)."),
    c("ink-muted", "#5E5B54", "#A8A49A", "Derived. Secondary text, captions, metadata on surface and surface-2 (5.74:1 or better in both themes)."),
    c("accent", "{cobalt}", "{cobalt}", "Primary-action fills, selected states, the mark's C."),
    c("on-accent", "{ivory}", "{ivory}", "Text and icons on accent (4.91:1)."),
    c("accent-ink", "{cobalt}", "#7FA6F5", "Links and accent-coloured text on surface (4.91:1 light; 6.81:1 dark)."),
    c("signal", "{red-orange}", "{red-orange}", "Alerts, destructive actions, launch-critical labels, the mark's S."),
    c("on-signal", "{charcoal}", "{charcoal}", "Text on signal fills (4.68:1). Never ivory text on signal at body size (3.34:1)."),
    c("signal-ink", "#D23400", "#FF6A33", "Derived. Red-orange as text on surface (4.71:1 light; 5.78:1 dark). On surface-2 light only 4.2:1: use at 24px+ there."),
    c("highlight", "{mustard}", "{mustard}", "Highlight fills, hazard stripes, badges, the mark's E."),
    c("on-highlight", "{charcoal}", "{charcoal}", "Text on highlight (10.04:1)."),
    c("mark-prompt", "{charcoal}", "{ivory}", "Fill of the mark's prompt cell: charcoal on light grounds, ivory on dark."),
    c("focus", "{cobalt}", "#7FA6F5", "2px solid focus ring with 2px offset; 4.91:1 (light) and 6.81:1 (dark) on surface."),
    # --- grid paper ---
    c("grid-line", "#1F1F1F2E", "#FAF9F624", "Grid paper minor lines, every space-3 (12px). Charcoal at 18% on ivory; ivory at 14% on charcoal."),
    c("grid-line-major", "#1F1F1F73", "#FAF9F659", "Grid paper major lines, every space-12 (48px; 4 squares). Charcoal at 45% / ivory at 35%."),
    c("pen-blue", "{cobalt}", "#7FA6F5", "Handwriting: the default pen. Notes, labels, sketches on grid paper (4.91:1 light, 6.81:1 dark)."),
    c("pen-red", "{red-orange}", "#FF6A33", "Handwriting: corrections, circles, arrows, questions. hand style 24px+ only on light paper (3.34:1); 5.78:1 dark."),
    c("marker", "#F4C43066", "#F4C43059", "Handwriting: mustard highlighter swipe behind words (40% / 35%). Text on it in ink or pen-blue, never pen-red."),
]

TYPE = {
    "fonts": [{"family": "Open Cherry", "file": "fonts/OpenCherry-Regular.otf", "weight": "400", "style": "normal"},
              {"family": "Excalifont", "file": "fonts/Excalifont-Regular-Latin.woff2", "weight": "400", "style": "normal"}],
    "families": {
        "display": "\"Open Cherry\", \"IBM Plex Sans\", system-ui, sans-serif",
        "sans": "\"IBM Plex Sans\", system-ui, sans-serif",
        "mono": "\"JetBrains Mono\", \"JetBrainsMono Nerd Font\", ui-monospace, Menlo, monospace",
        "hand": "Excalifont, Virgil, \"Comic Neue\", cursive",
    },
    "groups": [
        {"name": "Display", "family": "display", "styles": [
            {"name": "display-xl", "fontSize": "96px", "lineHeight": "88px", "fontWeight": 400, "letterSpacing": "0.01em", "sample": "Build Curious Things.", "usage": "Splash screens, posters, livery. One per composition."},
            {"name": "display-l", "fontSize": "64px", "lineHeight": "60px", "fontWeight": 400, "letterSpacing": "0.01em", "sample": "Ctrl Shift Engineering", "usage": "Landing-page heroes, box fronts."},
            {"name": "heading-1", "fontSize": "40px", "lineHeight": "44px", "fontWeight": 400, "letterSpacing": "0.02em", "sample": "Mission Profile", "usage": "Page titles."},
            {"name": "heading-2", "fontSize": "28px", "lineHeight": "32px", "fontWeight": 400, "letterSpacing": "0.02em", "sample": "Systems Overview", "usage": "Section titles."},
            {"name": "heading-3", "fontSize": "20px", "lineHeight": "24px", "fontWeight": 400, "letterSpacing": "0.03em", "sample": "Keycap Legends", "usage": "Card titles, keycap legends, small display."},
        ]},
        {"name": "Text", "family": "sans", "styles": [
            {"name": "body-l", "fontSize": "18px", "lineHeight": "28px", "fontWeight": 400, "sample": "We build software, tools, games and experiments.", "usage": "Lead paragraphs."},
            {"name": "body", "fontSize": "16px", "lineHeight": "24px", "fontWeight": 400, "sample": "Every element must earn its place.", "usage": "Default body copy, docs, UI."},
            {"name": "body-strong", "fontSize": "16px", "lineHeight": "24px", "fontWeight": 600, "sample": "Ship it on Tuesday.", "usage": "Inline emphasis, button text."},
            {"name": "body-s", "fontSize": "14px", "lineHeight": "20px", "fontWeight": 400, "sample": "Revision 2 · approved", "usage": "Dense UI, table cells."},
        ]},
        {"name": "Technical", "family": "mono", "styles": [
            {"name": "label", "fontSize": "12px", "lineHeight": "16px", "fontWeight": 600, "letterSpacing": "0.08em", "sample": "UNIT 01 · REV A", "usage": "Uppercase hardware labels, data-plate captions, eyebrow text."},
            {"name": "caption", "fontSize": "12px", "lineHeight": "16px", "fontWeight": 400, "letterSpacing": "0.02em", "sample": "Fig. 3 — construction grid, 12u module", "usage": "Figure captions, diagram callouts, legal lines."},
            {"name": "code", "fontSize": "14px", "lineHeight": "20px", "fontWeight": 400, "sample": "> cse build --target=curious", "usage": "Code, terminal, CLI output."},
        ]},
        {"name": "Hand", "family": "hand", "styles": [
            {"name": "hand-xl", "fontSize": "48px", "lineHeight": "48px", "fontWeight": 400, "sample": "Build Curious Things.", "usage": "Grid-paper headlines. One per sheet. Line height = 4 squares."},
            {"name": "hand-l", "fontSize": "32px", "lineHeight": "36px", "fontWeight": 400, "sample": "idea: keycap macro pad?", "usage": "Grid-paper titles and big callouts. 3 squares."},
            {"name": "hand", "fontSize": "24px", "lineHeight": "36px", "fontWeight": 400, "sample": "slots = 12u, same everywhere", "usage": "Notes and annotations on grid paper; the smallest size for pen-red. Sits on every third line."},
            {"name": "hand-s", "fontSize": "18px", "lineHeight": "24px", "fontWeight": 400, "sample": "(ask Sam re: tolerances)", "usage": "Asides and labels in pen-blue or ink only. 2 squares."},
        ]},
    ],
}

SPACING = [
    ("space-1", "4px", "Icon-to-label gap, hairline offsets."),
    ("space-2", "8px", "Tight stacks, tag padding."),
    ("space-3", "12px", "1 module (M). Gutter inside the mark; button padding-y; list gaps."),
    ("space-4", "16px", "Control padding-x, card padding (small)."),
    ("space-6", "24px", "2M. Card padding, component gaps."),
    ("space-9", "36px", "3M. Clear space around the mark at 204u scale; section gaps."),
    ("space-12", "48px", "4M. Layout gutters, page margins (desktop)."),
    ("space-18", "72px", "6M. Section spacing."),
    ("space-24", "96px", "8M. One mark cell. Hero spacing, poster margins."),
]

RADIUS = [
    ("radius-sm", "6px", "Tags, inputs, code chips. Matches the mark's terminal radius (6u)."),
    ("radius-md", "10px", "Buttons, cards, panels."),
    ("radius-lg", "20px", "Large tiles, splash panels, app-icon-style containers. Matches the mark's cell radius (20u)."),
    ("radius-cell", "20.8%", "Any square tile echoing a mark cell (keycaps, avatars, stickers): 20u on a 96u cell."),
    ("radius-pill", "999px", "Pills, slot-shaped cutouts, toggles."),
]

BORDER = [
    ("border-hair", "1px", "Decorative dividers in line."),
    ("border-control", "1.5px", "Control and card borders in line-strong."),
    ("border-plate", "2px", "Data plates and hardware labels; ink on surface."),
]

def tokens_obj():
    return {
        "name": "Ctrl Shift Engineering", "version": 1,
        "color": {"themes": THEMES, "tokens": COLOR},
        "type": TYPE,
        "spacing": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in SPACING]},
        "radius": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in RADIUS]},
        "borderWidth": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in BORDER]},
    }

def css():
    def val(v):
        return f"var(--{v[1:-1]})" if v.startswith("{") else v
    out = ["/* Ctrl Shift Engineering — generated from tokens.json */",
           "@font-face { font-family: \"Open Cherry\"; src: url(\"../fonts/OpenCherry-Regular.otf\") format(\"opentype\"); font-weight: 400; font-display: swap; }",
           "@font-face { font-family: \"Excalifont\"; src: url(\"../fonts/Excalifont-Regular-Latin.woff2\") format(\"woff2\"); font-weight: 400; font-display: swap; }",
           ":root, [data-theme=\"light\"] {"]
    out += [f"  --{t['name']}: {val(t['value']['light'])};" for t in COLOR]
    out += ["}", "[data-theme=\"dark\"] {"]
    out += [f"  --{t['name']}: {val(t['value']['dark'])};" for t in COLOR if t['value']['dark'] != t['value']['light'] or t['value']['light'].startswith('{')]
    out += ["}", "@media (prefers-color-scheme: dark) { :root:not([data-theme=\"light\"]) {"]
    out += [f"  --{t['name']}: {val(t['value']['dark'])};" for t in COLOR if t['value']['dark'] != t['value']['light']]
    out += ["} }", ":root {"]
    out += [f"  --font-{k}: {v};" for k, v in TYPE["families"].items()]
    out += [f"  --{n}: {v};" for n, v, _ in SPACING + RADIUS + BORDER]
    out += ["}"]
    for g in TYPE["groups"]:
        fam = g["family"]
        for s in g["styles"]:
            ls = f" letter-spacing: {s['letterSpacing']};" if "letterSpacing" in s else ""
            tt = " text-transform: uppercase;" if s["name"] == "label" else ""
            out.append(f".{s['name']} {{ font-family: var(--font-{fam}); font-size: {s['fontSize']}; line-height: {s['lineHeight']}; font-weight: {s['fontWeight']};{ls}{tt} }}")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    t = tokens_obj()
    os.makedirs(os.path.join(ROOT, "tokens"), exist_ok=True)
    json.dump(t, open(os.path.join(ROOT, "tokens", "tokens.json"), "w"), indent=2)
    open(os.path.join(ROOT, "tokens", "tokens.css"), "w").write(css())
    json.dump(t, open(os.path.join(ROOT, "ds", "project", "tokens.json"), "w"), indent=2)
    print("tokens ok", len(COLOR), "colors")
