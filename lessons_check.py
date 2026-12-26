#!/usr/bin/env python3
"""Check lessons.json for mistakes a lesson author can make, without running anything.

usage: lessons_check.py [lessons.json]

Errors stop CI. Warnings are advice for the author. It does not run any command;
verify.py does that. Run this first: it takes a fraction of a second and the messages
name the lesson and the field.
"""
import json, os, re, sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "lessons.json")
errors, warns = [], []
err = lambda l, m: errors.append(f"{l}: {m}")
warn = lambda l, m: warns.append(f"{l}: {m}")

try:
    data = json.load(open(path))
except (OSError, ValueError) as e:
    sys.exit(f"cannot read {path}: {e}")

lessons = data.get("lessons")
if not isinstance(lessons, list) or not lessons:
    sys.exit("lessons.json needs a non-empty 'lessons' list")

REQUIRED = {"id": str, "title": str, "idea": str, "text": str, "command": str, "expected_exit": int,
            "expected_contains": list, "expected_output": str, "note": str}
ADVICE = ("needs", "happened", "differs")  # the beginner help shown on each lesson page
OPTIONAL_STR = ("setup", "prep", "before", *ADVICE)
SECRET = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gh[ousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")
PERSONAL = re.compile(r"/Users/|/home/[a-z]|[\w.+-]+@[\w-]+\.[\w.]+")

ids = []
for n, l in enumerate(lessons, 1):
    tag = f"lesson {n} ({l.get('id', '?')})" if isinstance(l, dict) else f"lesson {n}"
    if not isinstance(l, dict):
        err(tag, "must be an object"); continue
    for k, t in REQUIRED.items():
        if k not in l:
            err(tag, f"missing '{k}'")
        elif not isinstance(l[k], t) or isinstance(l[k], bool):
            err(tag, f"'{k}' must be {t.__name__}")
        elif t is str and not l[k].strip():
            err(tag, f"'{k}' is empty")
    for k in OPTIONAL_STR:
        if k in l and not isinstance(l[k], str):
            err(tag, f"'{k}' must be a string")
    if "windows" in l:
        w = l["windows"]
        if not isinstance(w, dict):
            err(tag, "'windows' must be an object (it may be empty: {} means the same commands work in PowerShell)")
        else:
            for k, v in w.items():
                if k not in ("setup", "before", "command", "prep", "expected_contains", "expected_exit", "expected_output", "differs", "note"):
                    err(tag, f"windows has an unknown field '{k}'")
                elif k in ("setup", "before", "command", "prep", "expected_output", "differs", "note") and not isinstance(v, str):
                    err(tag, f"windows.{k} must be a string")
    for k in l:
        if k not in REQUIRED and k not in OPTIONAL_STR and k != "windows":
            err(tag, f"unknown field '{k}' (a typo? known optional fields: {', '.join(OPTIONAL_STR)})")
    i = l.get("id")
    if isinstance(i, str):
        ids.append(i)
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", i):
            err(tag, "id must be lowercase words joined by '-' (it becomes the page address)")
    if isinstance(l.get("expected_contains"), list):
        for s in l["expected_contains"]:
            if not isinstance(s, str) or not s:
                err(tag, "expected_contains must hold non-empty strings")
        if not l["expected_contains"]:
            warn(tag, "expected_contains is empty: the check only looks at the exit code")
    for k in ("setup", "before", "command", "prep"):
        v = l.get(k)
        if isinstance(v, str) and len(re.findall(r"<<\s*'?(\w+)'?\s*$", v, re.M)) != len([x for x in v.split("\n") if re.fullmatch(r"[A-Z]+", x.strip())]):
            err(tag, f"'{k}' has a heredoc that is not closed")
    blob = json.dumps(l)
    if SECRET.search(blob):
        err(tag, "looks like it contains a token or key; lessons must never hold a real one")
    if PERSONAL.search(l.get("command", "") + l.get("setup", "") + l.get("expected_output", "")):
        warn(tag, "contains a home path or an email address; use placeholders so the lesson works on any machine")
    if isinstance(l.get("idea"), str) and (len(l["idea"]) > 150 or l["idea"].count(". ") > 1):
        warn(tag, "idea should be one short sentence: one lesson, one idea")
    for k in ADVICE:
        if not l.get(k):
            warn(tag, f"no '{k}' text; the page shows a box for it")
    if isinstance(l.get("prep"), str) and not l.get("setup") and "install" not in l["prep"] and "generate-plugin" not in l["prep"] and "cp " not in l["prep"]:
        warn(tag, "prep is hidden from the learner; keep it to plumbing a learner would not need to see")

dupes = {i for i in ids if ids.count(i) > 1}
for d in sorted(dupes):
    err("lessons", f"duplicate id '{d}'")

known = set(ids)
placed = []
for p in data.get("parts", []):
    for i in p.get("lessons", []):
        placed.append(i)
        if i not in known:
            err(f"part '{p.get('title')}'", f"lists '{i}', which is not a lesson")
for i in known - set(placed):
    err("parts", f"lesson '{i}' is in no part, so it has no place in the menu")
for i in {x for x in placed if placed.count(x) > 1}:
    err("parts", f"lesson '{i}' is in more than one part")
# lessons must be listed in the order the parts present them, or the numbering on the page lies
if not errors and placed != ids:
    err("parts", "the order of lessons in 'lessons' differs from the order of the parts; the numbers on the page would not match")
for i in data.get("quick", []):
    if i not in known:
        err("quick", f"'{i}' is not a lesson")
inst = data.get("install")
if not isinstance(inst, dict):
    err("install", "add an 'install' object: lesson 1 shows it to people who do not have pvtr yet")
else:
    for k in ("unix", "windows"):
        v = inst.get(k) or {}
        if not (v.get("text") and v.get("commands")):
            err("install", f"install.{k} needs 'text' and 'commands'")
for g in data.get("glossary", []):
    if not (isinstance(g, list) and len(g) == 2 and all(isinstance(x, str) and x for x in g)):
        err("glossary", f"each entry is [word, definition]; got {g!r}")

for w in warns:
    print("warning:", w)
for e in errors:
    print("ERROR:  ", e)
print(f"\n{len(lessons)} lessons, {len(errors)} errors, {len(warns)} warnings")
sys.exit(1 if errors else 0)
