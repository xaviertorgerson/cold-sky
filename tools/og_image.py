"""Draw site/og.png (1200 x 630 link preview) from the built home page.
usage: python3 tools/og_image.py <folder with the built site> [chrome path]"""
import asyncio, os, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, CHROME = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "/usr/bin/google-chrome")
CSS = """.bar,.toc,.lede,.eyebrow,.stats,.paths,.map,.status,#home-ways,#home-map,.hero-fig .ctls,.hero-fig .out,.credit{display:none!important}
.shell{display:block!important;max-width:none!important;padding:0!important}main{max-width:none!important;margin:0!important;padding:0 56px!important}
.hero{display:grid;grid-template-columns:520px 1fr;gap:40px;align-items:center;height:630px;padding:0!important}
.hero h1{font-size:76px!important;margin:0!important}.hero-fig{margin:0!important}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await (await b.new_context(viewport={"width": 1200, "height": 630}, color_scheme="light")).new_page()
        await page.goto("http://localhost:8769/index.html"); await page.add_style_tag(content=CSS); await page.wait_for_timeout(1200)
        await page.screenshot(path=os.path.join(ROOT, "site", "og.png"))
        await b.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8769", "--directory", SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try: asyncio.run(main())
finally: srv.terminate()
