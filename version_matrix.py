#!/usr/bin/env python3
"""For every `pvtr ...` command in the docs, find the first pvtr release whose --help knows it.

Only `pvtr <command> --help` is run, so it is safe anywhere. A command "works" in a release when
every subcommand word and every flag in the docs line appears in that release's help
(same rule as docs_check.py). Flags that a release accepts but hides from --help (deprecated ones)
count as missing, so read the result as "documented in --help since", not "accepted since".

usage: version_matrix.py <docs-dir> <label=binary> [<label=binary> ...] [--json out.json]
       list releases oldest first
"""
import json, os, re, shlex, subprocess, sys
args = sys.argv[1:]; out_json = None
if "--json" in args:
    i = args.index("--json"); out_json = args[i + 1]; del args[i:i + 2]
if len(args) < 3: sys.exit(__doc__)
root = os.path.abspath(args[0])
bins = [(a.split("=", 1)[0], os.path.abspath(a.split("=", 1)[1])) for a in args[1:]]
cache = {}
def help_of(b, path):
    k = (b, tuple(path))
    if k not in cache:
        p = subprocess.run([b, *path, "--help"], capture_output=True, text=True, timeout=30)
        cache[k] = p.stdout + p.stderr
    return cache[k]
def subs(t):
    m = re.search(r"Available Commands:\n(.*?)(?:\n\n|\Z)", t, re.S)
    return {l.split()[0] for l in m.group(1).splitlines() if l.strip()} if m else set()
def ok(b, toks):
    path, i = [], 0
    while i < len(toks) and not toks[i].startswith("-"):
        if toks[i] in subs(help_of(b, path)): path.append(toks[i]); i += 1
        else:
            if not path and not toks[i].startswith(("<", "$")): return False, f"no command `{toks[i]}`"
            break
    h = help_of(b, path)
    longs = set(re.findall(r"--([a-zA-Z][\w-]*)", h)); shorts = set(re.findall(r"(?:^|\s)-([a-zA-Z]),", h, re.M))
    for t in toks[i:]:
        if t.startswith("--"):
            n = t[2:].split("=")[0]
            if n and n not in longs and n != "help": return False, f"no flag --{n}"
        elif re.fullmatch(r"-[a-zA-Z]", t) and t[1] not in shorts and t != "-h": return False, f"no flag {t}"
    return True, ""
rows = []
for dp, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.endswith(".md"): continue
        fp = os.path.join(dp, f); lines = open(fp, encoding="utf8").read().splitlines()
        fence = shell = False; n = 0
        while n < len(lines):
            l = lines[n]
            if l.strip().startswith("```"):
                if not fence:
                    t = l.strip().lstrip("`").strip(); lang = t.split()[0].lower() if t else ""
                    shell = lang in ("bash", "sh", "shell", "console", "zsh", "")
                fence = not fence; n += 1; continue
            if fence and shell:
                s = l.strip().lstrip("$ ").strip(); start = n + 1
                if s.startswith("pvtr ") or s == "pvtr":
                    while s.endswith("\\") and n + 1 < len(lines): n += 1; s = s[:-1] + " " + lines[n].strip()
                    s = re.split(r"\s(?:\||&&|;|>|2>)", s)[0]
                    try: toks = shlex.split(s)[1:]
                    except ValueError: toks = s.split()[1:]
                    res = {lab: ok(b, toks) for lab, b in bins}
                    rows.append({"file": os.path.relpath(fp, root), "line": start, "cmd": "pvtr " + " ".join(toks),
                                 "results": {k: [v[0], v[1]] for k, v in res.items()}})
            n += 1
labs = [l for l, _ in bins]
print(f"{len(rows)} documented command lines, releases: {', '.join(labs)}\n")
groups = {}
for r in rows:
    first = next((l for l in labs if r["results"][l][0]), None)
    broke = next((l for l in labs if first and labs.index(l) > labs.index(first) and not r["results"][l][0]), None)
    r["first"], r["broke_in"] = first, broke
    groups.setdefault(first or "never", []).append(r)
for k in labs + ["never"]:
    g = groups.get(k, [])
    print(f"first documented in {k}: {len(g)}" if k != "never" else f"not valid in any release tested: {len(g)}")
    for r in g:
        if k != labs[0]: print(f"   {r['file']}:{r['line']}  {r['cmd']}" + (f"   [{r['results'][labs[0]][1]} in {labs[0]}]" if k != 'never' else "   [" + r['results'][labs[-1]][1] + "]"))
bk = [r for r in rows if r["broke_in"]]
print(f"\nvalid in an older release but not in a newer one: {len(bk)}")
for r in bk: print(f"   {r['file']}:{r['line']}  {r['cmd']}  -> stops in {r['broke_in']}: {r['results'][r['broke_in']][1]}")
if out_json: json.dump(rows, open(out_json, "w"), indent=1)
