import sys, os
from playwright.sync_api import sync_playwright
# usage: render.py out.png width file1.svg [bg]
def render(pairs):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=1)
        for svgp, out, w, bg in pairs:
            src = open(svgp).read()
            pg.set_viewport_size({"width": w, "height": 100})
            pg.set_content(f"<html><body style='margin:0;background:{bg}'><div id=w style='width:{w}px;line-height:0'>{src}</div></body></html>")
            pg.eval_on_selector("svg", "s=>{s.style.width='100%';s.style.height='auto'}")
            pg.locator("#w").screenshot(path=out, omit_background=(bg=='transparent'))
        b.close()
if __name__ == "__main__":
    a = sys.argv[1:]
    render([(a[i], a[i+1], int(a[i+2]), a[i+3]) for i in range(0, len(a), 4)])
