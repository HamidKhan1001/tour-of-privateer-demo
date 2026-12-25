#!/usr/bin/env python3
"""Run the Tour of Privateer in your terminal, for real.

Each lesson shows its text, then runs the command with the real pvtr in a
throwaway home folder and checks the exit code and output against the lesson.
Nothing is faked: if pvtr changes, a lesson turns red.

usage: tour.py <path-to-pvtr-binary> [--auto]     (--auto = no pauses)
"""
import json, os, subprocess, sys, tempfile, time
from plugin import needs_plugin, readme_check_bin, go_env

args = [a for a in sys.argv[1:] if a != "--auto"]
auto = "--auto" in sys.argv
if len(args) != 1:
    sys.exit(__doc__)
binary = os.path.abspath(args[0])
here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(here, "lessons.json")))
B, D, G, R, C, X = "\033[1m", "\033[2m", "\033[32m", "\033[31m", "\033[36m", "\033[0m"

def pause(msg="  press Enter to run it "):
    if auto: time.sleep(1.2)
    else: input(D + msg + X)

def typed(text):
    for ch in text:
        sys.stdout.write(ch); sys.stdout.flush(); time.sleep(0.012 if auto else 0)
    print()

print(f"\n{B}Tour of Privateer{X}  {D}{data['topic']}{X}\n")
v = subprocess.run([binary, "version"], capture_output=True, text=True).stdout.strip()
print(f"{D}real pvtr binary: {binary}  (version: {v}){X}\n")
ok = 0
plugin_bin = None
if needs_plugin(data["lessons"]):
    print(f"{D}building the readme-check plugin once (needs Go)...{X}")
    try: plugin_bin = readme_check_bin(here)
    except RuntimeError as e: print(R + str(e) + X + "  (the readme-check lessons will fail)")
with tempfile.TemporaryDirectory() as d:
    home, work, bindir = (os.path.join(d, x) for x in ("home", "work", "bin"))
    for p in (home, work, bindir): os.mkdir(p)
    os.symlink(binary, os.path.join(bindir, "pvtr"))
    env = dict(os.environ, HOME=home, PATH=bindir + os.pathsep + os.environ["PATH"])
    for k in [k for k in env if k.startswith("PVTR_")]: del env[k]
    go_env(env, os.path.dirname(os.path.abspath(__file__)))
    for n, l in enumerate(data["lessons"], 1):
        # every lesson starts in a fresh empty folder, as its text says (same as verify.py)
        work = os.path.join(d, f"work{n}"); os.mkdir(work)
        print(f"{B}{n}. {l['title']}{X}\n   {l['idea']}\n   {l['text']}\n")
        if plugin_bin: env["READMECHECK_BIN"] = plugin_bin
        if l.get("prep"): subprocess.run(l["prep"], shell=True, cwd=work, env=env, capture_output=True)
        if l.get("setup"): subprocess.run(l["setup"], shell=True, cwd=work, env=env, capture_output=True)
        sys.stdout.write(f"{C}$ {X}"); typed(l["command"]); pause()
        p = subprocess.run(l["command"], shell=True, cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120)
        out = p.stdout.replace(d, "<tmp>").rstrip()
        print("\n".join("   " + line for line in out.splitlines()[:22]))
        if len(out.splitlines()) > 22: print(D + "   ... (output shortened)" + X)
        bad = [f"exit {p.returncode}, wanted {l['expected_exit']}"] if p.returncode != l["expected_exit"] else []
        bad += [f"missing {w!r}" for w in l["expected_contains"] if w not in p.stdout]
        ok += not bad
        print(f"\n   {G + 'PASS' if not bad else R + 'FAIL ' + '; '.join(bad)}{X}  {D}(checked against the lesson){X}\n")
        pause("  press Enter for the next lesson ")
print(f"{B}{ok} of {len(data['lessons'])} lessons pass against this pvtr build.{X}\n")
sys.exit(0 if ok == len(data["lessons"]) else 1)
