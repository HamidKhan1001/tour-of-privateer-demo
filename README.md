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

## Two layers of checking

1. **`docs_check.py`** (static, safe): finds every `pvtr ...` command in shell code blocks of a docs folder and checks, with `pvtr <cmd> --help`, that the subcommand and every flag exist. On 2026-12-17 it checked 48 command lines in the Privateer site docs and found 0 problems, so the maintainers are keeping commands and flags current. It runs daily in CI against `privateerproj/site` main, and I tested that it fails on deliberately wrong commands. Its limit: it cannot tell whether a command *means* what the docs say.
2. **`verify.py` and `repro/step6.sh`** (they run the steps): this is what catches a problem the static check cannot, like the one below.

## A real failure in the current how-to

`repro/step6.sh` follows the site's "Build a plugin" how-to, steps 1 to 6, exactly as written, against a pvtr build from main. On 2026-12-17 it shows two things:

1. Step 6 uses `--target my-target`, but the generated config defines `myService1`. The command fails with `target "my-target" is not defined under services`.
2. That failed run **exits 0**, so a CI job would report success. (In the SDK, `debugCommand` prints the error and returns normally. Reported in [privateer-sdk#671](https://github.com/privateerproj/privateer-sdk/issues/671); I have a small fix on a branch and will open a PR once the maintainers agree.)

The how-to also says a generated plugin "ships no go.sum", and it does ship one.

```bash
repro/step6.sh ./pvtr-bin ./pvtr/test/data/OSPS_Baseline_2026_02.yaml   # needs Go and network; first run takes a minute or two
```

This is the kind of mistake the lesson checks are meant to catch before a beginner does. Other contributors have open PRs against the same how-to (privateerproj/site #33, #34, #35), so I am not claiming these are unknown. I am showing that they can be found by running the steps and not by reading them.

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
| `docs_check.py` | Checks that every pvtr command and flag in a docs folder exists |
| `version_matrix.py` | Finds the first pvtr release that knows each documented command; results in [version-matrix.md](version-matrix.md) |
| `readme-check/` | A tiny plugin that needs no token: fails with no `README.md`, passes once you create one. Idea from Harsh Popat; see [readme-check/README.md](readme-check/README.md) |
| `repro/step6.sh` | Follows the how-to's steps 1 to 6 as written and shows where it breaks |
