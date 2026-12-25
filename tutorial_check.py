#!/usr/bin/env python3
"""Run a site tutorial exactly as written and report where the page and pvtr disagree.

docs_check.py asks "does this command and flag exist?". This asks the next question:
"if a beginner follows the page step by step, do they see what the page says they will?"

It reads the tutorial's Markdown, runs every shell block in a throwaway home folder, and
compares the real output with the text block that follows it. It also checks that the
results-file excerpts shown in the tutorial appear in the file pvtr really wrote.

usage: tutorial_check.py <tutorial.md> [--owner OWNER] [--repo REPO] [--json out.json]

The placeholders in the tutorial (my-org, my-repo, your_github_token) are filled from
--owner, --repo and the TOUR_GITHUB_TOKEN environment variable. Without a token, the steps
that call the GitHub API are reported as skipped, not failed. The token is passed through
the environment and removed from anything this script prints or saves.

How a line is compared: timestamps are dropped, runs of spaces collapse, digits match any
digits, <placeholders> match any text, and "..." inside a line matches anything. A line that starts with "..." is skipped. A line
that only shows an example result for someone else's repository ("[ERROR] OSPS-...") is a
soft check: reported, but it does not fail the run.
"""
import datetime, difflib, json, os, re, subprocess, sys, tempfile, time

args = sys.argv[1:]
def opt(name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
out_json = opt("--json")
owner = opt("--owner", "privateerproj")
repo = opt("--repo", "site")
if len(args) != 1:
    sys.exit(__doc__)
token = os.environ.get("TOUR_GITHUB_TOKEN", "")

TS = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+(?:Z|[-+]\d{4})\s+")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def parse(md_path):
    """Return the tutorial as a list of blocks: heading, lang, body, and the paragraph before it."""
    text = open(md_path).read()
    if text.startswith("---"):
        text = text.split("---", 2)[2]
    blocks, heading, para, prev, fence = [], "", [], "", None
    for line in text.splitlines():
        if fence is None:
            m = re.match(r"^```(\w*)\s*$", line)
            if m:
                fence = {"lang": m.group(1), "body": [], "heading": heading, "before": (" ".join(para) or prev).strip()}
                continue
            if line.startswith("## "):
                heading = line[3:].strip(); para = []; prev = ""
            elif line.strip():
                para.append(line.strip())
            elif para:
                prev = " ".join(para); para = []
        else:
            if line.startswith("```"):
                fence["body"] = "\n".join(fence["body"]); blocks.append(fence); fence = None; para = []; prev = ""
            else:
                fence["body"].append(line)
    return blocks


def fill(s):
    return s.replace("my-org", owner).replace("my-repo", repo)


def norm(s):
    s = TS.sub("", ANSI.sub("", s.strip()))
    return re.sub(r"\s+", " ", s)


def line_regex(expected):
    parts = re.split(r"(<[^>]+>|\d+|\.\.\.)", norm(expected))
    def piece(p):
        if p.startswith("<") and p.endswith(">"):
            return ".+"
        if p == "...":
            return ".*"
        return r"\d+" if p.isdigit() else re.escape(p)
    return re.compile("".join(piece(p) for p in parts))


def compare(expected_block, actual):
    """Return (missing_hard, missing_soft) expected lines that no actual line matches."""
    actual_lines = [norm(l) for l in actual.splitlines() if l.strip()]
    actual_tokens = set(" ".join(actual_lines).split())
    hard, soft = [], []
    for raw in expected_block.splitlines():
        if not raw.strip() or raw.strip() == "..." or raw.strip().startswith("..."):
            continue
        rx = line_regex(fill(raw))
        if any(rx.fullmatch(a) for a in actual_lines):
            continue
        if set(norm(fill(raw)).split()) <= actual_tokens:  # e.g. "ls" prints one name per line
            continue
        want = norm(fill(raw))
        near = difflib.get_close_matches(want, actual_lines, n=1, cutoff=0.6)
        shown = want + ("  <-- closest real line: " + near[0] if near else "")
        (soft if want.startswith("[ERROR] OSPS-") else hard).append(shown)
    return hard, soft


def excerpt_missing(excerpt, filetext):
    """Every segment of the excerpt (split on '...') must appear in the file, ignoring indentation."""
    flat = "\n".join(l.strip() for l in filetext.splitlines())
    bad = []
    for seg in re.split(r"^\s*\.\.\.\s*$", excerpt, flags=re.M):
        seg = "\n".join(l.strip() for l in fill(seg).strip().splitlines())
        if seg and seg not in flat:
            bad.append(seg)
    return bad


def redact(s):
    return s.replace(token, "<token>") if token else s


blocks = parse(args[0])
checks = []
def record(step, kind, status, detail="", command=""):
    checks.append({"step": step, "kind": kind, "status": status, "command": command, "detail": detail})
    mark = {"pass": "PASS", "drift": "DRIFT", "soft": "NOTE", "skipped": "SKIP", "error": "FAIL"}[status]
    print(f"[{mark}] {step}: {command or kind}" + (f"\n        {detail}" if detail else ""))

with tempfile.TemporaryDirectory() as d:
    home, work = os.path.join(d, "home"), os.path.join(d, "work")
    os.mkdir(home); os.mkdir(work)
    env = dict(os.environ, HOME=home, PATH=os.path.join(home, ".privateer", "bin") + os.pathsep + os.environ["PATH"])
    for k in [k for k in env if k.startswith("PVTR_") or k == "TOUR_GITHUB_TOKEN"]:
        del env[k]
    if token:
        env["TOUR_TOKEN_VALUE"] = token
    cwd, last_output, ran_run, needs_token_skipped = work, "", False, False

    for i, b in enumerate(blocks):
        step = b["heading"] or "(intro)"
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if b["lang"] == "bash":
            cmds = [c for c in b["body"].splitlines() if c.strip()]
            for cmd in cmds:
                uses_token = "your_github_token" in cmd
                if uses_token and not token:
                    record(step, "run", "skipped", "no TOUR_GITHUB_TOKEN, so the steps that call GitHub are skipped", cmd)
                    needs_token_skipped = True
                    last_output = None
                    break
                if cmd.startswith("ls ") and needs_token_skipped:
                    record(step, "run", "skipped", "depends on the skipped run", cmd); last_output = None; continue
                real = fill(cmd).replace("your_github_token", '"$TOUR_TOKEN_VALUE"')
                script = f'cd "{cwd}" && {{ {real}\n}}; rc=$?; echo "__PWD__=$PWD"; exit $rc'
                # a download can fail for reasons that are not the tutorial's fault, so retry it
                for attempt in range(3 if "curl" in cmd else 1):
                    try:
                        p = subprocess.run(["bash", "-c", script], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
                        out, rc = p.stdout, p.returncode
                    except subprocess.TimeoutExpired:
                        out, rc = "timed out after 300s", 124
                    if rc == 0:
                        break
                    time.sleep(15)
                m = re.search(r"^__PWD__=(.*)$", out, flags=re.M)
                if m:
                    cwd = m.group(1); out = out[:m.start()].rstrip("\n")
                out = redact(out)
                last_output = out
                shown = cmd.replace("your_github_token", "<token>")
                if "pvtr run" in cmd:
                    ran_run = True
                if rc in (2, 3, 4, 124, 126, 127):
                    record(step, "run", "error", f"exit {rc}: {out.strip()[-300:]}", shown)
                    continue
                # the expected output is the text block right after this bash block
                if nxt and nxt["lang"] == "text" and cmd is cmds[-1]:
                    hard, soft = compare(nxt["body"], out)
                    if hard:
                        record(step, "output", "drift", "page says, but pvtr did not print: " + " | ".join(hard), shown)
                    elif soft:
                        record(step, "output", "soft", "example line not seen for this repository: " + " | ".join(soft), shown)
                    else:
                        record(step, "output", "pass", "", shown)
                else:
                    record(step, "run", "pass", f"exit {rc}", shown)
        elif b["lang"] == "yaml" and re.search(r"named `([^`]+)`", b["before"]):
            name = re.search(r"named `([^`]+)`", b["before"]).group(1)
            open(os.path.join(cwd, name), "w").write(fill(b["body"]) + "\n")
            record(step, "file", "pass", "", f"write {name} from the page")
        elif b["lang"] == "yaml":
            results = os.path.join(cwd, "results", repo, f"{repo}.yaml")
            if not os.path.exists(results):
                record(step, "excerpt", "skipped", f"no results file at results/{repo}/{repo}.yaml (the run was skipped or failed)")
                continue
            bad = excerpt_missing(b["body"], open(results).read())
            if bad:
                record(step, "excerpt", "drift", "the page shows lines the real results file does not contain: " + " || ".join(s.replace("\n", " / ") for s in bad))
            else:
                record(step, "excerpt", "pass", "the excerpt appears in the real results file")

hard = [c for c in checks if c["status"] in ("drift", "error")]
summary = {"tutorial": os.path.basename(args[0]), "checked_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
           "target": f"{owner}/{repo}", "token_used": bool(token), "passed": sum(c["status"] == "pass" for c in checks),
           "drift": len(hard), "skipped": sum(c["status"] == "skipped" for c in checks), "checks": checks}
print(f"\n{summary['passed']} steps match, {summary['drift']} disagree, {summary['skipped']} skipped")
if out_json:
    json.dump(summary, open(out_json, "w"), indent=1)
sys.exit(1 if hard else 0)
