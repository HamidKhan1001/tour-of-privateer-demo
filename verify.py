#!/usr/bin/env python3
"""Run every lesson's commands in a throwaway home and check the results.

A lesson whose command no longer behaves as its text says fails here, in CI,
before a newcomer reaches it. HOME is a fresh temp folder per lesson, so the
real ~/.privateer is never touched.

usage: verify.py <path-to-pvtr-binary> [--json results.json] [--commit <sha>]

With --json, the real output of every lesson is saved too, so the tour page
can show what pvtr actually printed, not what the lesson author typed.
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile
from plugin import needs_plugin, readme_check_bin, go_env

args = sys.argv[1:]
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
out_json, commit = opt("--json"), opt("--commit")
if len(args) != 1:
    sys.exit(__doc__)
binary = os.path.abspath(args[0])
WIN = sys.platform == "win32"
# On Windows the lessons run in PowerShell 7 (pwsh). A lesson opts in with a "windows" object holding
# whatever differs (setup, command, prep, expected_contains, expected_exit); one without it is skipped, not failed.
def shell(cmd, cwd, env, timeout):
    if WIN:
        return subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", cmd], cwd=cwd, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
    return subprocess.run(cmd, shell=True, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
results = []
here = os.path.dirname(os.path.abspath(__file__))
lessons = json.load(open(os.path.join(here, "lessons.json")))["lessons"]

plugin_bin, plugin_err = None, None
if needs_plugin(lessons):
    try:
        plugin_bin = readme_check_bin(here)
    except RuntimeError as e:
        plugin_err = str(e)

failed = 0
skipped = 0
for n, l in enumerate(lessons, 1):
    if WIN:
        if "windows" not in l:
            skipped += 1
            results.append({"id": l["id"], "pass": None, "skipped": True, "exit": None, "problems": [], "output": ""})
            print(f"[SKIP] {n}. {l['title']}  (no Windows version yet)")
            continue
        l = {**l, **l["windows"]}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        home, work, bindir = (os.path.join(d, x) for x in ("home", "work", "bin"))
        for p in (home, work, bindir):
            os.mkdir(p)
        if WIN:
            shutil.copy(binary, os.path.join(bindir, "pvtr.exe"))
        else:
            os.symlink(binary, os.path.join(bindir, "pvtr"))
        env = dict(os.environ, HOME=home, PATH=bindir + os.pathsep + os.environ["PATH"])
        if WIN:
            env["USERPROFILE"] = home  # Go finds the home folder here on Windows
        for k in [k for k in env if k.startswith("PVTR_")]:
            del env[k]
        go_env(env, here)
        problems = []
        if plugin_bin:
            env["READMECHECK_BIN"] = plugin_bin
        if l.get("prep"):  # hidden plumbing, not shown to the learner
            if "READMECHECK_BIN" in l["prep"] and plugin_err:
                problems.append(plugin_err[:120])
            else:
                s = shell(l["prep"], work, env, 300)
                if s.returncode:
                    problems.append("prep failed: " + s.stdout.strip()[:80])
        if l.get("setup") and not problems:
            s = shell(l["setup"], work, env, 120)
            if s.returncode:
                problems.append("setup failed: " + s.stdout.strip()[:80])
        # stderr is merged into stdout so the captured output reads in the order a terminal shows it
        try:
            p = shell(l["command"], work, env, 400)
        except subprocess.TimeoutExpired as e:
            # a slow hub must show up as a failed lesson, not crash the whole run
            partial = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            p = subprocess.CompletedProcess(l["command"], 124, partial, "")
            problems.append("timed out after 400s")
        out = p.stdout
        if p.returncode != l["expected_exit"] and p.returncode != 124:
            problems.append(f"exit {p.returncode}, wanted {l['expected_exit']}")
        for want in l["expected_contains"]:
            if want not in out:
                problems.append(f"output is missing {want!r}")
        failed += bool(problems)
        clean = out.replace(d, "<tmp>").replace(home, "~")
        clean = re.sub(r"\x1b\[[0-9;]*m", "", clean).rstrip()
        results.append({"id": l["id"], "pass": not problems, "exit": p.returncode,
                        "problems": problems, "output": clean[:6000]})
        print(f"[{'PASS' if not problems else 'FAIL'}] {n}. {l['title']}" + ("" if not problems else "  <- " + "; ".join(problems)))
ran = len(lessons) - skipped
print(f"\n{ran - failed} of {ran} lessons pass" + (f" ({skipped} skipped: no Windows version yet)" if skipped else ""))
if out_json:
    v = subprocess.run([binary, "version"], capture_output=True, text=True).stdout.strip()
    json.dump({"checked_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
               "pvtr_version": v, "pvtr_commit": commit or "", "platform": "windows" if WIN else "unix",
               "passed": ran - failed, "total": ran, "skipped": skipped, "lessons": results}, open(out_json, "w"), indent=1)
sys.exit(1 if failed else 0)
