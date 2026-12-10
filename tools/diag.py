import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://hacks0921.github.io/donggyeong-sanchaek/"

JS = r"""
() => {
  const de = document.documentElement;
  const vw = window.innerWidth;
  const out = {vw, innerWidth: vw, scrollWidth: de.scrollWidth, bodyScrollWidth: document.body.scrollWidth,
               clientWidth: de.clientWidth, visualViewport: window.visualViewport ? {w: window.visualViewport.width, scale: window.visualViewport.scale} : null,
               offenders: []};
  const all = document.querySelectorAll('*');
  for (const el of all) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.5 || r.left < -0.5) {
      const cs = getComputedStyle(el);
      out.offenders.push({
        tag: el.tagName.toLowerCase(),
        id: el.id || '',
        cls: (el.className && typeof el.className === 'string') ? el.className : '',
        left: +r.left.toFixed(1), right: +r.right.toFixed(1), width: +r.width.toFixed(1),
        pos: cs.position, ovx: cs.overflowX, ml: cs.marginLeft, mr: cs.marginRight,
        txt: (el.textContent || '').trim().slice(0, 40)
      });
    }
  }
  return out;
}
"""

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for w, h in [(360, 800), (390, 844)]:
            ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                            is_mobile=True, has_touch=True, locale="ko-KR",
                                            timezone_id="Asia/Seoul")
            page = await ctx.new_page()
            await page.goto(URL, wait_until="networkidl" if False else "networkidle")
            await page.wait_for_timeout(1200)
            r = await page.evaluate(JS)
            print(f"=== {w}x{h} ===")
            print(json.dumps({k: v for k, v in r.items() if k != "offenders"}, ensure_ascii=False))
            print("offenders:", len(r["offenders"]))
            for o in r["offenders"][:40]:
                print("  ", json.dumps(o, ensure_ascii=False))
            await page.screenshot(path=f"work/donggyeong-sanchaek/preview/diag-{w}.png", full_page=False)
            await ctx.close()
        await browser.close()

asyncio.run(main())
