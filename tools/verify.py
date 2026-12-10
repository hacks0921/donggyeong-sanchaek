import asyncio, json, sys, threading, functools, http.server
from playwright.async_api import async_playwright

ROOT = "/workspace/work/donggyeong-sanchaek"
PORT = 8871

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def serve():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

serve()

JS = r"""
() => {
  const de = document.documentElement;
  const vw = window.innerWidth;
  const out = {innerWidth: vw, clientWidth: de.clientWidth, scrollWidth: de.scrollWidth,
               bodyScrollWidth: document.body.scrollWidth,
               vv: window.visualViewport ? {w: window.visualViewport.width, scale: window.visualViewport.scale} : null,
               offenders: []};
  for (const el of document.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.5 || r.left < -0.5) {
      out.offenders.push({tag: el.tagName.toLowerCase(), id: el.id || '', cls: (typeof el.className === 'string' ? el.className : ''),
        left: +r.left.toFixed(1), right: +r.right.toFixed(1), w: +r.width.toFixed(1), pos: getComputedStyle(el).position,
        txt: (el.textContent || '').trim().slice(0, 30)});
    }
  }
  const h1 = document.querySelector('.hero h1');
  out.h1 = h1 ? h1.innerText.replace(/\n/g, ' / ') : null;
  out.badge = (document.querySelector('.hero__badge') || {}).innerText || null;
  const tg = document.querySelector('.nav-toggle');
  if (tg) { const cs = getComputedStyle(tg); const r = tg.getBoundingClientRect();
    out.toggle = {bg: cs.backgroundColor, color: cs.color, border: cs.borderColor, right: +r.right.toFixed(1), visible: r.width > 0}; }
  return out;
}
"""

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for w, h in [(360, 800), (390, 844)]:
            ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                            is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
            page = await ctx.new_page()
            await page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="networkidle")
            await page.wait_for_timeout(800)
            print(f"=== {w}x{h} ===")
            print(json.dumps(await page.evaluate(JS), ensure_ascii=False, indent=1))
            await page.screenshot(path=f"preview/fix-{w}.png")
            # below the fold: stats + reasons
            await page.evaluate("window.scrollTo(0, document.querySelector('.hero').offsetHeight - 40)")
            await page.wait_for_timeout(700)
            await page.screenshot(path=f"preview/fix-{w}-2.png")
            # scrolled header + drawer opened
            await page.evaluate("window.scrollTo(0, 900)")
            await page.wait_for_timeout(700)
            await page.screenshot(path=f"preview/fix-{w}-3.png")
            await page.locator(".nav-toggle").click()
            await page.wait_for_timeout(600)
            print("drawer open:", json.dumps(await page.evaluate(JS), ensure_ascii=False))
            await page.screenshot(path=f"preview/fix-{w}-drawer.png")
            await ctx.close()
        await browser.close()

asyncio.run(main())
