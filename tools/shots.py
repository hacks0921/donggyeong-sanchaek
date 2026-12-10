import asyncio, json, threading, functools, http.server
from playwright.async_api import async_playwright

ROOT = "/workspace/work/donggyeong-sanchaek"
PORT = 8872

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()

TARGETS = [("#recommend", "rec"), ("#menu", "menu"), ("#branches", "branch"), ("#perks", "perks"), ("#reserve", "reserve"), (".footer", "footer")]

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 360, "height": 800}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        page = await ctx.new_page()
        await page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="networkidle")
        await page.wait_for_timeout(600)
        for sel, name in TARGETS:
            await page.evaluate("""(s)=>{const el=document.querySelector(s);window.scrollTo(0, el.getBoundingClientRect().top+window.scrollY-70);}""", sel)
            await page.wait_for_timeout(800)
            await page.screenshot(path=f"preview/v3-{name}.png")
        print("overflow:", await page.evaluate("""()=>{const de=document.documentElement;return {sw:de.scrollWidth, iw:window.innerWidth, bw:document.body.scrollWidth};}"""))
        await browser.close()

asyncio.run(main())
