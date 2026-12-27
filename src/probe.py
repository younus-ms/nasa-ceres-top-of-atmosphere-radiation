import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-gpu"])
    pg = br.new_page(viewport={"width":1400,"height":1000})
    pg.goto("file://.", wait_until="load")
    pg.wait_for_timeout(800)
    out = pg.evaluate("""() => {
      const S = JSON.parse(document.getElementById('snapshot-data').textContent);
      const flat = [];
      S.maps.net.forEach(r => r.forEach(v => { if (v !== null) flat.push(v); }));
      flat.sort((a,b)=>a-b);
      const q = f => flat[Math.floor(flat.length*f)];
      const scales = Array.from(document.querySelectorAll('.scale')).map(s => s.textContent.trim());
      const bars = Array.from(document.querySelectorAll('#screen-overview svg.chart rect')).slice(0,12).map(r => [r.getAttribute('fill'), r.getAttribute('width')]);
      const texts = Array.from(document.querySelectorAll('#screen-overview svg.chart text')).map(t=>t.textContent).slice(0,20);
      return {net_q: [q(0.02), q(0.5), q(0.98)], min: flat[0], max: flat[flat.length-1], scales, bars, texts};
    }""")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:2500])
    br.close()
