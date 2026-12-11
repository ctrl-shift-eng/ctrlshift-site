import os, json, glob, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=json.load(open(f"{ROOT}/ds/assets.json")); inv={v:k for k,v in A.items()}
tok=open(f"{ROOT}/tokens/tokens.css").read().replace("../fonts/",f"file://{ROOT}/fonts/")
css=open(f"{ROOT}/ds/project/components/bundle.css").read()
out="/tmp/claude-0/prev"; os.makedirs(out,exist_ok=True)
names=sys.argv[1:] or [os.path.basename(os.path.dirname(p)) for p in glob.glob(f"{ROOT}/ds/project/components/*/preview.html")]
with sync_playwright() as p:
    b=p.chromium.launch()
    for n in names:
        h=open(f"{ROOT}/ds/project/components/{n}/preview.html").read()
        for bid,fn in inv.items(): h=h.replace(f"/_blob/{bid}",f"file://{ROOT}/svg/{fn}")
        h=h.replace("<head>",f"<head><style>{tok}\n{css}</style>",1)
        for th in ("light","dark"):
            hh=h.replace("<html lang=\"en\">",f"<html lang=\"en\" data-theme=\"{th}\">")
            f=f"{out}/{n}-{th}.html"; open(f,"w").write(hh)
            pg=b.new_page(viewport={"width":960,"height":300}); pg.goto("file://"+f); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(800)
            pg.screenshot(path=f"{out}/{n}-{th}.png",full_page=True); pg.close()
    b.close()
print("done")
