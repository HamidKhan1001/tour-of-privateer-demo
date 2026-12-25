#!/usr/bin/env python3
"""Write some lessons as a tutorial page in the Privateer site's own Markdown format.

usage: export_site.py <part title or number> [--out content/tutorials/look-around.md] [--weight 2]

The site (privateerproj/site, Hugo) keeps tutorials as Markdown with front matter: a numbered
heading per step, a ```bash block for each command and a ```text block for what you should see.
That is also the format tutorial_check.py reads, so an exported page can be run the same way
the site's first-run tutorial is. Nothing here is hand-written twice: edit lessons.json and export again.

Only lessons that stand alone export cleanly. A lesson with hidden `prep` (it installs a plugin
the learner never sees) or a `setup` that repeats an earlier step is refused, with the reason.
"""
import json, os, sys

args = sys.argv[1:]
def opt(name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
out = opt("--out")
weight = opt("--weight", "2")
if len(args) != 1:
    sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(here, "lessons.json")))
byid = {l["id"]: l for l in data["lessons"]}
parts = data["parts"]
want = args[0]
part = parts[int(want) - 1] if want.isdigit() else next((p for p in parts if p["title"].lower() == want.lower()), None)
if not part:
    sys.exit(f"no part {want!r}; parts are: " + ", ".join(f"{i}. {p['title']}" for i, p in enumerate(parts, 1)))

INSTALL = '/bin/bash -c "$(curl -sSL https://raw.githubusercontent.com/privateerproj/pvtr/main/install.sh)"'
steps, seen_setup = [], set()
for id_ in part["lessons"]:
    l = byid[id_]
    if l.get("prep"):
        sys.exit(f"{id_}: has hidden prep ({l['prep'][:50]}...). A site tutorial cannot hide a step, so move it into setup or leave this lesson out.")
    if l.get("setup") in seen_setup:
        sys.exit(f"{id_}: its setup repeats an earlier step")
    steps.append(l)
    if l.get("setup"):
        seen_setup.add(l["setup"])

def fence(lang, body):
    return f"```{lang}\n{body.rstrip()}\n```"

md = ["---", f"title: {part['title']}", f"description: {part['blurb']}", f"weight: {weight}", "---", "",
      "<!-- Generated from lessons.json by export_site.py. Edit the lesson there and export again. -->", "",
      part["blurb"] + " Each step shows the command and what you should see.", "",
      "You need a macOS or Linux terminal. On Windows, use WSL.", "",
      "## 1. Install Privateer", "", "Run the install script:", "", fence("bash", INSTALL), ""]
n = 1
for l in steps:
    n += 1
    md += [f"## {n}. {l['title']}", "", l["idea"] + " " + l["text"], ""]
    if l.get("setup"):
        md += ["First:", "", fence("bash", l["setup"]), ""]
    md += ["Run:", "", fence("bash", l["command"]), "", "You should see:", "", fence("text", l["expected_output"]), ""]
    if l.get("note"):
        md += [l["note"], ""]
text = "\n".join(md).rstrip() + "\n"
if out:
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w").write(text)
    print(f"wrote {out}: {len(steps) + 1} steps from part '{part['title']}'")
else:
    print(text)
