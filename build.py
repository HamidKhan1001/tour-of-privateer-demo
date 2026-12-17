#!/usr/bin/env python3
import json, os
h = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(h, "lessons.json")))
rp = os.path.join(h, "results.json")
data["results"] = json.load(open(rp)) if os.path.exists(rp) else None
t = open(os.path.join(h, "template.html")).read()
open(os.path.join(h, "index.html"), "w").write(t.replace("__LESSONS__", json.dumps(data).replace("</", "<\\/")))
print("wrote index.html", "(with real results)" if data["results"] else "(NO results.json: output panels will say so)")
