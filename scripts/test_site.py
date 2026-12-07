"""Playwright smoke test: search for E21, 4C, 'לא מנקז'; screenshots. Usage: test_site.py BASE_URL [outdir]"""
import sys, asyncio
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip("/") + "/"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/workspace"
async def main():
    async with async_playwright() as p:
        try: b = await p.chromium.launch(channel="chrome")
        except Exception: b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}, locale="he-IL", color_scheme="light")
        pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        r = await pg.goto(BASE); print("home", r.status)
        ok = True
        for term, expect in [("E21", "E21"), ("4C", "4C"), ("לא מנקז", "מנקז")]:
            await pg.fill("#q", ""); await pg.fill("#q", term)
            await pg.wait_for_function("e => [...document.querySelectorAll('#live .res')].some(x => x.innerText.includes(e))", arg=expect, timeout=8000)
            items = await pg.locator("#live .res").all_inner_texts()
            hit = any(expect in t for t in items)
            ok &= hit
            print(f"search {term!r}: {len(items)} results, match={hit}; top: {[i.replace(chr(10),' | ')[:70] for i in items[:4]]}")
        await pg.fill("#q", "E21"); await pg.wait_for_timeout(700)
        await pg.screenshot(path=f"{OUT}/fixbase-home.png")
        r = await pg.goto(BASE + "search/?q=" + "לא מנקז"); await pg.wait_for_selector("#live .res", timeout=8000)
        print("search page results:", await pg.locator("#live .res").count())
        r = await pg.goto(BASE + "code/samsung-washer-4c/"); print("code page", r.status)
        await pg.screenshot(path=f"{OUT}/fixbase-code.png", full_page=False)
        m = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="he-IL", color_scheme="dark")
        mp = await m.new_page(); mp.on("pageerror", lambda e: errs.append(str(e)))
        r = await mp.goto(BASE); print("mobile home", r.status)
        await mp.fill("#q", "לא מנקז"); await mp.wait_for_selector("#live .res")
        sw = await mp.evaluate("document.documentElement.scrollWidth"); print("mobile scrollWidth", sw)
        await mp.screenshot(path=f"{OUT}/fixbase-mobile-dark.png")
        await mp.goto(BASE + "brand/bosch/dishwasher/"); sw2 = await mp.evaluate("document.documentElement.scrollWidth"); print("mobile table scrollWidth", sw2)
        print("js errors:", errs)
        print("ALL OK" if ok and not errs and sw <= 392 else "CHECK")
        await b.close()
asyncio.run(main())
