#!/usr/bin/env python3
"""Run every lesson's commands in a throwaway home and check the results.

A lesson whose command no longer behaves as its text says fails here, in CI,
before a newcomer reaches it. HOME is a fresh temp folder per lesson, so the
real ~/.privateer is never touched.

usage: verify.py <path-to-pvtr-binary> [--json results.json] [--commit <sha>]

With --json, the real output of every lesson is saved too, so the tour page
can show what pvtr actually printed, not what the lesson author typed.
"""
import datetime, json, os, re, subprocess, sys, tempfile

args = sys.argv[1:]
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
out_json, commit = opt("--json"), opt("--commit")
if len(args) != 1:
    sys.exit(__doc__)
binary = os.path.abspath(args[0])
results = []
here = os.path.dirname(os.path.abspath(__file__))
lessons = json.load(open(os.path.join(here, "lessons.json")))["lessons"]

failed = 0
for n, l in enumerate(lessons, 1):
    with tempfile.TemporaryDirectory() as d:
        home, work, bindir = (os.path.join(d, x) for x in ("home", "work", "bin"))
        for p in (home, work, bindir):
            os.mkdir(p)
        os.symlink(binary, os.path.join(bindir, "pvtr"))
        env = dict(os.environ, HOME=home, PATH=bindir + os.pathsep + os.environ["PATH"])
        for k in [k for k in env if k.startswith("PVTR_")]:
            del env[k]
        problems = []
        if l.get("setup"):
            s = subprocess.run(l["setup"], shell=True, cwd=work, env=env, capture_output=True, text=True, timeout=120)
            if s.returncode:
                problems.append("setup failed: " + (s.stdout + s.stderr).strip()[:80])
        p = subprocess.run(l["command"], shell=True, cwd=work, env=env, capture_output=True, text=True, timeout=120)
        out = p.stdout + p.stderr
        if p.returncode != l["expected_exit"]:
            problems.append(f"exit {p.returncode}, wanted {l['expected_exit']}")
        for want in l["expected_contains"]:
            if want not in out:
                problems.append(f"output is missing {want!r}")
        failed += bool(problems)
        clean = out.replace(d, "<tmp>").replace(home, "~")
        clean = re.sub(r"\x1b\[[0-9;]*m", "", clean).rstrip()
        results.append({"id": l["id"], "pass": not problems, "exit": p.returncode,
                        "problems": problems, "output": clean[:2500]})
        print(f"[{'PASS' if not problems else 'FAIL'}] {n}. {l['title']}" + ("" if not problems else "  <- " + "; ".join(problems)))
print(f"\n{len(lessons) - failed} of {len(lessons)} lessons pass")
if out_json:
    v = subprocess.run([binary, "version"], capture_output=True, text=True).stdout.strip()
    json.dump({"checked_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
               "pvtr_version": v, "pvtr_commit": commit or "", "passed": len(lessons) - failed,
               "total": len(lessons), "lessons": results}, open(out_json, "w"), indent=1)
sys.exit(1 if failed else 0)
