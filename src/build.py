#!/usr/bin/env python3
"""Inline CSS, snapshot, analyses, verification and JS into one offline HTML file."""
import json, os
SRC = "."
OUT = "."
tpl = open(os.path.join(SRC, "index.template.html")).read()
css = open(os.path.join(SRC, "app.css")).read()
js = open(os.path.join(SRC, "app.js")).read()
snap = open(".").read()
import re
_an = json.load(open("."))
_AR = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+(?:[ \u060C\u061B]+[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+)*")
def _isolate(t):
    """Wrap Arabic runs in RTL isolates so a left-to-right formula keeps its
    numbers and operators in logical order while Arabic words stay intact."""
    return _AR.sub(lambda m: "\u2067" + m.group(0) + "\u2069", t)
for _it in _an["items"]:
    _it["formula"]["ar"] = _isolate(_it["formula"]["ar"])
    _it["formula"]["en"] = _isolate(_it["formula"]["en"])
an = json.dumps(_an, ensure_ascii=False, separators=(",", ":"))
vpath = "."
verify = ""
if os.path.exists(vpath):
    verify = '<script id="verify-data" type="application/json">' + open(vpath).read() + '</script>'
html = (tpl.replace("{{CSS}}", css).replace("{{VERIFY}}", verify)
           .replace("{{SNAPSHOT}}", snap).replace("{{ANALYSES}}", an).replace("{{JS}}", js))
open(OUT, "w").write(html)
print("built", OUT, len(html), "bytes")
