# Tour of Privateer (prototype)

An interactive tutorial for the [Privateer](https://github.com/privateerproj) `pvtr` CLI, built as a working prototype for my LFX Mentorship application to the *Privateer Mentorship Project: Tutorial Platform*. It is **unofficial** and not part of the Privateer project.

**Live page:** https://hamidkhan1001.github.io/tour-of-privateer-demo/

## What is real here

Every lesson is a real `pvtr` command with a stated exit code and expected output. The green box under each lesson is not text I typed. It is the output captured from running that command with a `pvtr` binary built from `privateerproj/pvtr` main, in a throwaway home folder, with the commit and time shown above it.

A GitHub Action rebuilds `pvtr` from main every day, re-runs all lessons and republishes the page. If `pvtr` changes and a lesson stops matching, the run fails and the page shows the lesson in red, so the tutorial finds out before a learner does. This already happened once while I was building it: between my pvtr builds of 2026-12-16 and 2026-12-17, "run with no config" changed from exit 5 to exit 4 with a new message (I did not track down which commit). The check failed, I rewrote the lesson, and the lesson's note records the change.

## Run it yourself

```bash
git clone https://github.com/privateerproj/pvtr && (cd pvtr && go build -o ../pvtr-bin .)
python3 verify.py ./pvtr-bin                      # PASS or FAIL per lesson
python3 verify.py ./pvtr-bin --json results.json  # also saves the real output
python3 build.py                                  # rebuilds index.html from lessons.json + results.json
python3 tour.py ./pvtr-bin                        # walk the lessons live in your terminal
```

No dependencies beyond Python 3 and a `pvtr` binary. Lessons run with `HOME` set to a temporary folder, so your real `~/.privateer` is never touched. `PVTR_*` environment variables are cleared.

## What this is not

- It does not run commands for you in the browser. Learners run them in their own terminal, and the page tells them what they should see.
- It covers six lessons from one topic (run plugins with the CLI). It is a prototype of the lesson format and the checking, not the full platform.
- Progress is stored in the browser (`localStorage`) only.
- `pvtr info` needs network access to grc.store, so that lesson can fail offline. The others do not need a network.

## Files

| File | Purpose |
|---|---|
| `lessons.json` | Lesson text, command, expected exit code and expected output |
| `verify.py` | Runs every lesson against a real binary and checks it |
| `tour.py` | The same checks as a guided terminal walkthrough |
| `build.py`, `template.html` | Build the static page (`index.html`) |
| `results.json` | Output captured by the last verification run |
