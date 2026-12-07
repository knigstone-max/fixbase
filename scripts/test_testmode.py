"""Playwright check: a test-mode page renders, and searching 'טסט' returns test-mode results. Usage: test_testmode.py BASE_URL SHOT_PATH"""
import asyncio, sys
from playwright.async_api import async_playwright
B, SHOT = sys.argv[1].rstrip("/"), sys.argv[2]
async def main():
    ok = True
    async with async_playwright() as p:
        br = await p.chromium.launch(channel="chrome")
        pg = await br.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        r = await pg.goto(B + "/test-mode/samsung-fridge-rt53-rt43/")
        h1 = await pg.inner_text("h1"); rows = await pg.locator("table tbody tr").count()
        print("test-mode page", r.status, "|", h1, "| table rows:", rows)
        ok &= r.status == 200 and rows > 10 and "Samsung" in h1
        await pg.screenshot(path=SHOT, full_page=False)
        for q in ["טסט", "מצב שירות", "test mode"]:
            await pg.goto(B + "/"); await pg.click("#q"); await pg.fill("#q", q)
            try:
                await pg.wait_for_function("()=>[...document.querySelectorAll('#live .res')].some(x=>x.innerText.includes('TEST'))", timeout=8000)
                res = [(await x.inner_text()).replace("\n", " | ") for x in await pg.query_selector_all("#live .res")]
                print(f"search {q!r}: {len(res)} results; top: {res[:3]}")
            except Exception as e:
                print(f"search {q!r}: FAIL {e}"); ok = False
        r = await pg.goto(B + "/code/samsung-dryer-tc-dv90t/"); t = await pg.content()
        print("code page tC dv90t", r.status, "test-mode link:", "test-mode/samsung-dryer-dv90t-heatpump" in t)
        ok &= r.status == 200
        print("js errors:", errs); ok &= not errs
        await br.close()
    print("ALL OK" if ok else "CHECK")
asyncio.run(main())
