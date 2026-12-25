# Tour of Privateer (prototype)

An interactive tutorial for the [Privateer](https://github.com/privateerproj) `pvtr` CLI, built as a working prototype for my LFX Mentorship application to the *Privateer Mentorship Project: Tutorial Platform*. It is **unofficial** and not part of the Privateer project.

**Live page:** https://hamidkhan1001.github.io/tour-of-privateer-demo/

## What is real here

Every lesson is a real `pvtr` command with a stated exit code and expected output. The green box under each lesson is not text I typed. It is the output captured from running that command with a `pvtr` binary built from `privateerproj/pvtr` main, in a throwaway home folder, with the commit and time shown above it.

A GitHub Action rebuilds `pvtr` from main every day, re-runs all lessons and republishes the page. If `pvtr` changes and a lesson stops matching, the run fails and the page shows the lesson in red, so the tutorial finds out before a learner does. This already happened once while I was building it: between my pvtr builds of 2026-12-16 and 2026-12-17, "run with no config" changed from exit 5 to exit 4 with a new message (I did not track down which commit). The check failed, I rewrote the lesson, and the lesson's note records the change.

## The page

![The overview page: route chart of the lessons, status panels, findings](screenshots/overview-light.png)

A lesson page shows the command, what you should see, what pvtr really printed on the last run, and what to do if yours differs (this one is lesson 12, where a changed plugin is refused):

![A lesson page](screenshots/lesson.png)

The evidence page lists what each daily check found:

![The evidence page](screenshots/evidence.png)

Dark theme:

![The overview in the dark theme](screenshots/overview-dark.png)

These are screenshots of the built page, with the data from one CI run. The page itself is the source of truth.

`index.html` is built by `build.py` from `lessons.json`, `template.html` and the three check files, so what a visitor sees is whatever CI last measured. It has three views: an overview, one page per lesson (`#lesson/<id>`, so a lesson can be linked), and `#evidence`, which lists what each check found, including where the site's tutorial and pvtr disagree.

The look follows the Privateer docs site: its colours, fonts (copied from its `static/fonts`, all open licences), nautical chart grid and status chips. The route chart, icons and diagrams are drawn for this prototype and are not the project's artwork or logo. Light and dark follow your system; `?theme=light` or `?theme=dark` forces one, which helps when sharing a view.

## Run it yourself

```bash
git clone https://github.com/privateerproj/pvtr && (cd pvtr && go build -o ../pvtr-bin .)
python3 verify.py ./pvtr-bin                      # PASS or FAIL per lesson
python3 verify.py ./pvtr-bin --json results.json  # also saves the real output
python3 build.py                                  # rebuilds index.html from lessons.json + results.json
python3 tour.py ./pvtr-bin                        # walk the lessons live in your terminal
```

No dependencies beyond Python 3 and a `pvtr` binary. Lessons run with `HOME` set to a temporary folder, so your real `~/.privateer` is never touched. `PVTR_*` environment variables are cleared.

## Three layers of checking

1. **`docs_check.py`** (static, safe): finds every `pvtr ...` command in shell code blocks of a docs folder and checks, with `pvtr <cmd> --help`, that the subcommand and every flag exist. On 2026-12-17 it checked 48 command lines in the Privateer site docs and found 0 problems, so the maintainers are keeping commands and flags current. It runs daily in CI against `privateerproj/site` main, and I tested that it fails on deliberately wrong commands. Its limit: it cannot tell whether a command *means* what the docs say.
2. **`verify.py` and `repro/step6.sh`** (they run the steps): this is what catches a problem the static check cannot, like the one below.

3. **`tutorial_check.py`** (runs the site's own tutorial): reads `first-run.md`, runs every shell block as written in a throwaway home with the latest *release* (the install script, as a learner would), and compares what pvtr prints with the text block under each command. It also checks that the results-file excerpts in steps 5 and 6 appear in the file pvtr wrote. In CI it runs against a public repository with the temporary token GitHub Actions gives each run, so no personal token is involved. Without a token it skips the steps that call GitHub. I tested that it reports a changed line: with the tutorial's "Successfully installed" line and its table header edited, it flagged both. Its limit: it compares output lines, so it cannot tell whether the prose around them is still true.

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

- It does not run commands for you in the browser. Each lesson has a replay box that types the command and prints the output a real run captured, and it says so on the page. Learners run the commands in their own terminal.
- It covers fourteen lessons from one topic (run plugins with the CLI): from `pvtr version`, to a first passing result with no token, to reading the result file, seeing pvtr refuse a changed plugin, and generating and running a plugin of your own. It is a prototype of the lesson format and the checking, not the full platform.
- The lessons that need the network (`pvtr info`, installing the scanner) can fail offline. The readme-check lessons need Go to build the plugin once; `verify.py` does that for you and marks them failed with a clear message if Go is missing.
- Progress is stored in the browser (`localStorage`) only.
- `pvtr info` needs network access to grc.store, so that lesson can fail offline. The others do not need a network.

## Files

| File | Purpose |
|---|---|
| `lessons.json` | Lesson text, command, expected exit code and expected output. `setup` is shown to the learner; `prep` is hidden plumbing (installing a plugin) |
| `verify.py` | Runs every lesson against a real binary and checks it |
| `tour.py` | The same checks as a guided terminal walkthrough |
| `build.py`, `template.html`, `fonts/` | Build the static page (`index.html`); `build.py --data DIR --out FILE` builds a preview from other check files |
| `results.json` | Output captured by the last verification run |
| `docs_check.py` | Checks that every pvtr command and flag in a docs folder exists |
| `version_matrix.py` | Finds the first pvtr release that knows each documented command; results in [version-matrix.md](version-matrix.md) |
| `plugin.py` | Builds `readme-check/` once so lessons can install it; used by `verify.py` and `tour.py` |
| `lessons_check.py` | Checks `lessons.json` for author mistakes (missing fields, bad ids, an unclosed heredoc, a token pasted by accident) without running anything |
| `LESSONS.md` | How to add a lesson |
| `DESIGN.md` | The choices for turning this prototype into a platform, and what I do not know |
| `tutorial_check.py` | Runs a site tutorial as written and reports where the page and pvtr disagree |
| `readme-check/` | A tiny plugin that needs no token: fails with no `README.md`, passes once you create one. Idea from Harsh Popat; see [readme-check/README.md](readme-check/README.md) |
| `repro/step6.sh` | Follows the how-to's steps 1 to 6 as written and shows where it breaks |
