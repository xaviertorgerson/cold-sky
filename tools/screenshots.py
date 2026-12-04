"""Take the documentation figures from the website's own 3D viewer.

Needs Playwright for Python and a Chrome binary. three.js is loaded from a local copy:
  EO_THREE_SRC=vendor/three.min.js python3 site/build.py   (then copy three.min.js into <site copy>/vendor/)
usage: python3 tools/screenshots.py <folder with the built site> [chrome path]
"""
import asyncio
import os
import subprocess
import sys
import time

from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1]
CHROME = sys.argv[2] if len(sys.argv) > 2 else "/usr/bin/google-chrome"
PORT = 8766
SLIDE = "([sel, v]) => { const i = document.querySelector(sel + ' input[type=range]'); i.value = v; i.dispatchEvent(new Event('input')); }"
CLICK = "([sel, name]) => { [...document.querySelectorAll(sel + ' .seg button')].find(b => b.textContent === name).click(); }"


async def main():
    out = os.path.join(ROOT, "docs", "figures")
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = await (await b.new_context(viewport={"width": 1100, "height": 1000}, device_scale_factor=1.5, color_scheme="light")).new_page()
        await page.goto("http://localhost:%d/index.html#design" % PORT)
        await page.wait_for_selector("[data-widget=viewer-reference] canvas", timeout=20000)
        ref, pf = "[data-widget=viewer-reference]", "[data-widget=viewer-pathfinder]"

        async def shot(sel, name):
            await page.wait_for_timeout(500)
            await page.locator(sel + " .stage").screenshot(path=os.path.join(out, name + ".png"))

        await shot(ref, "reference")
        await page.evaluate(CLICK, [ref, "As the Sun sees it"])
        await shot(ref, "reference_sun_view")
        await page.evaluate("location.hash = 'pathfinder'")
        await page.wait_for_selector(pf + " canvas", timeout=20000)
        await shot(pf, "pathfinder_deployed")
        await page.evaluate(SLIDE, [pf, 0])
        await shot(pf, "pathfinder_stowed")
        await page.evaluate(SLIDE, [pf, 2])
        await shot(pf, "pathfinder_exploded")
        await page.evaluate(SLIDE, [pf, 1])
        await page.evaluate(CLICK, [pf, "Under the fin"])
        await shot(pf, "pathfinder_fin")
        await b.close()

srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--directory", SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    asyncio.run(main())
finally:
    srv.terminate()
print("figures written to docs/figures")
