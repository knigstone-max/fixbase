"""Live check: test-mode pages render SVG diagrams in light + dark at 390px; saves stitched screenshots.
Usage: python test_live_tm.py BASE id1 id2 id3"""
import sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
base, ids = sys.argv[1], sys.argv[2:]
ok = True
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for n, i in enumerate(ids, 1):
        shots = []
        for scheme in ("light", "dark"):
            ctx = b.new_context(viewport={"width": 390, "height": 1200}, color_scheme=scheme, device_scale_factor=2)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            r = pg.goto(f"{base}test-mode/{i}/?v=live", wait_until="networkidle")
            svgs = pg.locator("svg.panel-svg").count()
            hl = pg.locator("svg.panel-svg .pnl-hl").count()
            bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
            sw = pg.evaluate("document.documentElement.scrollWidth")
            fill = pg.evaluate("getComputedStyle(document.querySelector('.pnl-body')).fill")
            print(i, scheme, r.status, "svgs", svgs, "highlighted", hl, "bg", bg, "panel", fill, "scrollW", sw, "errs", errs)
            ok &= r.status == 200 and svgs > 0 and hl > 0 and sw <= 390 and not errs
            h1 = pg.locator("h1").first; h1.scroll_into_view_if_needed()
            fig = pg.locator("section.tm-proc").first
            shots.append(Image.open(io.BytesIO(fig.screenshot())))
            ctx.close()
        W = sum(s.width for s in shots) + 20; H = max(s.height for s in shots)
        out = Image.new("RGB", (W, H), "white"); x = 0
        for s in shots: out.paste(s, (x, 0)); x += s.width + 20
        out.save(f"/workspace/fixbase-tm-{n}.png")
    b.close()
print("ALL OK" if ok else "FAIL")
