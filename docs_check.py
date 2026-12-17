#!/usr/bin/env python3
"""Check every `pvtr ...` command in a docs folder against a real pvtr binary.

Nothing is executed except `pvtr <command> --help`, so it is safe to run anywhere.
For each command line found in a shell code block (bash, sh, shell, console, zsh or unlabeled) it checks that
  - every subcommand word exists (read from the parent's "Available Commands"), and
  - every --long / -s flag exists in that command's help (own flags or inherited).
It cannot judge whether the *meaning* is right, only that the command still exists
with those flags. Findings need a human to confirm before anyone reports them.

usage: docs_check.py <pvtr-binary> <docs-dir> [--json out.json]
"""
import json, os, re, shlex, subprocess, sys

args = sys.argv[1:]
out_json = None
if "--json" in args:
    i = args.index("--json"); out_json = args[i + 1]; del args[i:i + 2]
if len(args) != 2: sys.exit(__doc__)
binary, root = os.path.abspath(args[0]), os.path.abspath(args[1])
_cache = {}

def help_of(path):
    k = tuple(path)
    if k not in _cache:
        p = subprocess.run([binary, *path, "--help"], capture_output=True, text=True, timeout=30)
        _cache[k] = (p.returncode, p.stdout + p.stderr)
    return _cache[k]

def subcommands(text):
    m = re.search(r"Available Commands:\n(.*?)(?:\n\n|\Z)", text, re.S)
    return {l.split()[0] for l in m.group(1).splitlines() if l.strip()} if m else set()

def flags_in(text):
    longs = set(re.findall(r"--([a-zA-Z][\w-]*)", text))
    shorts = set(re.findall(r"(?:^|\s)-([a-zA-Z]),", text, re.M))
    return longs, shorts

def check(tokens):
    problems, path = [], []
    i = 0
    while i < len(tokens) and not tokens[i].startswith("-"):
        rc, h = help_of(path)
        if tokens[i] in subcommands(h):
            path.append(tokens[i]); i += 1
        else:
            if not path and not tokens[i].startswith(("<", "$")):
                problems.append(f"`pvtr {tokens[i]}` is not a pvtr command")
            break
    rc, h = help_of(path)
    longs, shorts = flags_in(h)
    for t in tokens[i:]:
        if t.startswith("--"):
            name = t[2:].split("=")[0]
            if name and name not in longs and name != "help":
                problems.append(f"flag --{name} does not exist for `pvtr {' '.join(path)}`".replace("pvtr ``", "pvtr"))
        elif re.fullmatch(r"-[a-zA-Z]", t) and t[1] not in shorts and t != "-h":
            problems.append(f"flag {t} does not exist for `pvtr {' '.join(path)}`")
    return path, problems

total = bad = 0
findings = []
for dp, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.endswith(".md"): continue
        fp = os.path.join(dp, f); lines = open(fp, encoding="utf8").read().splitlines()
        in_fence = False; shell = False; n = 0
        while n < len(lines):
            line = lines[n]
            if line.strip().startswith("```"):
                if not in_fence:
                    lang = line.strip().lstrip("`").strip().split()[0].lower() if line.strip().lstrip("`").strip() else ""
                    shell = lang in ("bash", "sh", "shell", "console", "zsh", "")
                in_fence = not in_fence; n += 1; continue
            if in_fence and shell:
                s = line.strip().lstrip("$ ").strip(); start = n + 1
                if s.startswith("pvtr ") or s == "pvtr":
                    while s.endswith("\\") and n + 1 < len(lines):
                        n += 1; s = s[:-1] + " " + lines[n].strip()
                    s = re.split(r"\s(?:\||&&|;|>|2>)", s)[0]
                    try: toks = shlex.split(s)[1:]
                    except ValueError: toks = s.split()[1:]
                    total += 1
                    path, probs = check(toks)
                    if probs:
                        bad += 1
                        findings.append({"file": os.path.relpath(fp, root), "line": start, "command": "pvtr " + " ".join(toks), "problems": probs})
            n += 1
for f in findings:
    print(f"{f['file']}:{f['line']}: {f['command']}\n    -> " + "; ".join(f["problems"]))
print(f"\nchecked {total} pvtr command lines in {root}: {bad} reference something that does not exist in this pvtr build")
if out_json: json.dump({"total": total, "bad": bad, "findings": findings}, open(out_json, "w"), indent=1)
