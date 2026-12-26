# Tour of Privateer (unofficial prototype)

An interactive tutorial for the [Privateer](https://github.com/privateerproj) `pvtr` CLI, and a way to keep it correct. I built it as a prototype for my LFX Mentorship application (Privateer Mentorship Project: Tutorial Platform). It is not part of the Privateer project.

**Live page:** https://hamidkhan1001.github.io/tour-of-privateer-demo/

![The overview page](screenshots/overview-light.png)

## The idea

Every lesson is a real `pvtr` command with an expected exit code and expected output. CI builds `pvtr` from `main` every day, runs every lesson in a throwaway home folder, and publishes the page with what `pvtr` actually printed. If `pvtr` changes and a lesson stops being true, the page shows it in red before a learner finds out.

That happened once while I was building it. Between my builds of 2026-12-16 and 2026-12-17, "run with no config" changed from exit 5 to exit 4 with a new message. The check failed and I rewrote the lesson.

![A lesson page](screenshots/lesson.png)

## What is checked

| Script | What it does | Its limit |
|---|---|---|
| `verify.py` | Runs every lesson against a real `pvtr` and compares exit code and output | Proves the command behaves as the lesson says, not that the explanation is good |
| `tutorial_check.py` | Runs the site's first-run tutorial as written, with the latest release, and compares what `pvtr` prints with the text under each command | Compares output lines only |
| `docs_check.py` | Checks that every `pvtr` command and flag in the site docs exists, using `--help` | Cannot tell whether a command means what the docs say |
| `lessons_check.py` | Checks `lessons.json` for author mistakes before anything runs | Format only |

The evidence page lists what each found on the last run, including where the site's tutorial and `pvtr` disagree. While they disagree, CI shows a warning and the page says so. A failing lesson, which is mine to fix, fails the run after the page is published.

## What running the steps found

These came from running the docs as a beginner would, not from reading them. Details and dates are in [PLAN.md](PLAN.md).

- Merged: pvtr#407 (exit codes documented), privateer-sdk#703 (`uninstall` and `verify` exit 4, not 1, for a plugin that is not installed).
- Open: site#44 (`--silent` does nothing), site#45 (the build-a-plugin how-to), privateer-sdk#712 (some commands exit 1 for a usage mistake).
- `repro/step6.sh` follows the build-a-plugin how-to as written and shows where it breaks. It is the kind of mistake lesson checks are meant to catch.

## Run it yourself

```bash
git clone https://github.com/privateerproj/pvtr && (cd pvtr && go build -o ../pvtr-bin .)
python3 lessons_check.py                          # is lessons.json well formed?
python3 verify.py ./pvtr-bin                      # PASS or FAIL per lesson
python3 verify.py ./pvtr-bin --json results.json  # also saves the real output
python3 build.py                                  # builds index.html
python3 tour.py ./pvtr-bin                        # walk the lessons in your terminal
```

Python 3 and a `pvtr` binary are enough for most lessons. Lessons run with `HOME` set to a temporary folder, so your real `~/.privateer` is never touched. The lessons that build a plugin need Go.

## Limits

- It does not run commands in the browser. Each lesson has a replay box that prints output a real run captured, and says so. Learners run the commands in their own terminal.
- Fifteen lessons on one topic (running plugins with the CLI). It shows the lesson format and the checking, not a finished platform. [DESIGN.md](DESIGN.md) lists the open choices.
- Every lesson also has a PowerShell 7 version, run in CI on `windows-latest` (a failure there is shown on the page but does not fail the run yet). Windows PowerShell 5.1 and `cmd` are untested. One difference you will meet: `pvtr install --local` keeps the `.exe` in the plugin's name there.
- Two lessons need the network (`pvtr info`, installing the scanner). The plugin-building lessons also need Go.
- The install steps at the top of lesson 1 are copied from the official install guide. CI starts with pvtr already built, so it does not run them on a clean machine. The first beginner who tried the Tour got stuck on lesson 1 because there were no install steps, which is why they are there now.
- Progress is kept in the browser (`localStorage`) only.

The look follows the Privateer docs site: its colours, its fonts (copied from `static/fonts`, SIL Open Font License, see [fonts/README.md](fonts/README.md)) and its chart grid. The route chart and icons are drawn for this prototype and are not the project's artwork.

## Files

| File | Purpose |
|---|---|
| `lessons.json` | All lessons. How to add one: [LESSONS.md](LESSONS.md) |
| `verify.py`, `tour.py` | Run the lessons against a binary (CI check, and a terminal walkthrough) |
| `tutorial_check.py`, `docs_check.py`, `lessons_check.py` | The other checks above |
| `export_site.py`, `site-format/` | Writes a part as a page in the Privateer site's Markdown format; CI checks it with `tutorial_check.py` |
| `build.py`, `template.html`, `fonts/` | Build the page (`build.py --data DIR --out FILE` builds a preview from other result files) |
| `plugin.py`, `readme-check/` | A tiny plugin that needs no token: fails with no `README.md`, passes once you create one. Idea from Harsh Popat; see [readme-check/README.md](readme-check/README.md) |
| `version_matrix.py` | First `pvtr` release that knows each documented command: [version-matrix.md](version-matrix.md) |
| `repro/step6.sh` | Follows the how-to's steps 1 to 6 as written |
| `PLAN.md`, `DESIGN.md` | What I found, and the choices for a real platform |
