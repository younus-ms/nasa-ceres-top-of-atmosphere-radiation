#!/usr/bin/env python3
"""Drive the built HTML in real Chrome: run the in-app self test, pull the
figures the page prints, and capture screenshots."""
import json, os
from playwright.sync_api import sync_playwright

HTML = "file://."
OUT = "."
os.makedirs(OUT, exist_ok=True)

an = json.load(open("."))
keymap = {}
for it in an["items"]:
    for i, fg in enumerate(it["figures"]):
        if fg.get("key"):
            keymap[fg["key"]] = [it["id"], i]

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                           args=["--no-sandbox", "--disable-gpu"])
    pg = br.new_page(viewport={"width": 1400, "height": 1000})
    console = []
    pg.on("console", lambda m: console.append([m.type, m.text]) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: console.append(["pageerror", str(e)]))
    pg.goto(HTML, wait_until="load")
    pg.wait_for_timeout(1200)
    self_test = pg.evaluate("window.__selfTest()")
    rendered = pg.evaluate("""(keys) => {
        const out = {};
        for (const k in keys) {
            const [id, idx] = keys[k];
            const el = document.getElementById('fig-' + id + '-' + idx);
            out[k] = el ? el.textContent.replace(/\\s+/g,' ').trim() : null;
        }
        return out;
    }""", keymap)
    shots = {}
    for lang in ("ar", "en"):
        pg.evaluate("l => { const s=document.getElementById('lang-select'); s.value=l; s.dispatchEvent(new Event('change')); }", lang)
        pg.wait_for_timeout(300)
        for scr in ("overview", "series", "compare", "sim", "analyses", "sources"):
            pg.evaluate("s => { document.getElementById('tab-' + s).click(); }", scr)
            pg.wait_for_timeout(500)
            path = OUT + "/" + lang + "-" + scr + ".png"
            pg.screenshot(path=path, full_page=(scr in ("overview", "sources")))
            shots[lang + "-" + scr] = path
    br.close()

json.dump({"self_test": self_test, "rendered": rendered, "console": console, "shots": shots},
          open(".", "w"), indent=1)
print(json.dumps({"steps": self_test["steps"], "errors": self_test["errors"][:5],
                  "problems": self_test["problems"][:10], "n_keys": len(rendered),
                  "console": console[:5]}, indent=1))
