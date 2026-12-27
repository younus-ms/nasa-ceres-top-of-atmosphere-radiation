from playwright.sync_api import sync_playwright
import os
OUT="."; os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-gpu"])
    pg=br.new_page(viewport={"width":1400,"height":1000}, device_scale_factor=2)
    pg.goto("file://.", wait_until="load"); pg.wait_for_timeout(900)
    for lang in ("ar","en"):
        pg.evaluate("l=>{const s=document.getElementById('lang-select');s.value=l;s.dispatchEvent(new Event('change'));}", lang)
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{document.getElementById('tab-overview').click();}"); pg.wait_for_timeout(400)
        cards = pg.query_selector_all("#screen-overview .card")
        for i,c in enumerate(cards[:5]):
            c.screenshot(path=OUT+f"/zoom-{lang}-ov{i}.png")
        pg.evaluate("()=>{document.getElementById('tab-sim').click();}"); pg.wait_for_timeout(500)
        sims = pg.query_selector_all("#screen-sim .sim")
        for i,c in enumerate(sims[:2]):
            c.screenshot(path=OUT+f"/zoom-{lang}-sim{i}.png")
        pg.evaluate("()=>{document.getElementById('tab-analyses').click();}"); pg.wait_for_timeout(500)
        an = pg.query_selector_all("#screen-analyses .analysis")
        an[0].screenshot(path=OUT+f"/zoom-{lang}-an0.png")
        pg.evaluate("()=>{document.getElementById('tab-series').click();}"); pg.wait_for_timeout(500)
        pg.query_selector("#screen-series .card").screenshot(path=OUT+f"/zoom-{lang}-series.png")
    br.close()
print("done")
