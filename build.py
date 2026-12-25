#!/usr/bin/env python3
"""Build index.html from lessons.json + the captured check results.

usage: build.py [--data DIR] [--out FILE]

results.json and results-windows.json (verify.py on Linux or macOS, and on Windows), docs-check.json (docs_check.py) and tutorial-check.json
(tutorial_check.py) are read from DIR (default: this folder) and embedded in the page.
A missing file is fine: the page says that check has no data.
"""
import json, os, sys

h = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
def opt(name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
data_dir = opt("--data", h)
out = opt("--out", os.path.join(h, "index.html"))

def load(name):
    p = os.path.join(data_dir, name)
    return json.load(open(p)) if os.path.exists(p) else None

data = json.load(open(os.path.join(h, "lessons.json")))
data["results"] = load("results.json")
data["docs"] = load("docs-check.json")
data["tutorial"] = load("tutorial-check.json")
data["windows"] = load("results-windows.json")
t = open(os.path.join(h, "template.html")).read()
open(out, "w").write(t.replace("__LESSONS__", json.dumps(data).replace("</", "<\\/")))
have = [k for k in ("results", "docs", "tutorial", "windows") if data[k]]
print("wrote", out, "with:", ", ".join(have) or "no check data")
