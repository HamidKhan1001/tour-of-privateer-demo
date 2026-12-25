# Adding a lesson

A lesson is one entry in `lessons.json`. You write data, not code. Two scripts then
check it: `lessons_check.py` catches mistakes in the entry, and `verify.py` runs the
command against a real pvtr and fails the build if the lesson stops being true.

## The loop

```bash
python3 lessons_check.py                 # a second: is the entry well formed?
python3 verify.py /path/to/pvtr          # runs every lesson in a throwaway home folder
python3 build.py && open index.html      # see the page
```

Run `verify.py` with `--json results.json` and `build.py` shows what pvtr really
printed under each lesson.

## The fields

| Field | Required | What it is |
|---|---|---|
| `id` | yes | Lowercase words joined by `-`. It is the page address (`#lesson/my-id`), so do not rename one that is published |
| `title` | yes | What the learner will do, as a short phrase |
| `idea` | yes | The one thing this lesson teaches, in one sentence |
| `text` | yes | What to do, in two or three sentences |
| `command` | yes | What the learner runs. May hold several lines |
| `expected_exit` | yes | The exit code of `command` as the shell sees it. If the lesson prints `echo "exit code: $?"`, this is the exit of the whole line, usually 0 |
| `expected_contains` | yes | Strings that must appear in the output. Keep them to the lines the lesson is about. Never put a version number, a timestamp or a path here |
| `expected_output` | yes | What the learner sees, for the page. Use `<a version number>` or `...` where output varies |
| `note` | yes | One more fact worth knowing |
| `needs` | no, but warned | What the learner needs before starting |
| `happened` | no, but warned | What the command did, in plain words |
| `differs` | no, but warned | What to check if the output is not the same |
| `setup` | no | Commands the learner runs first, in an empty folder. Shown on the page and run before `command` |
| `before` | no | Commands shown on the page but not run by `verify.py` (for example, building from a clone). Lines starting with `#` are comments |
| `prep` | no | Hidden plumbing that `verify.py` runs first, such as installing a plugin the lesson then uses. The learner does not see it, so anything they need to do themselves goes in `setup` or `before` |

| `windows` | no | The same lesson for PowerShell 7 on Windows: an object holding whatever differs (`setup`, `before`, `command`, `prep`, `expected_contains`, `expected_exit`). `{}` means the commands work unchanged. A lesson without it is skipped on Windows, and the page says so |

New lessons also go into a part in `parts` (that is the menu) in the same order as in `lessons`.

## What makes a good lesson

- **One idea.** If the title needs "and", it is two lessons.
- **A command that can be run on a fresh machine**, in an empty folder, without your files and without a token. The tour never asks for a real token.
- **Output the learner can compare.** If a line changes on every run (a time, a path, a hash), leave it out of `expected_contains` and show `...` in `expected_output`.
- **The failure is part of the lesson.** If the most likely mistake has a clear error, show it, and say in `differs` what it means.
- **Say what you know.** If you did not run it on Windows, do not claim it works there.

## Environment inside `verify.py`

Each lesson runs in a fresh folder with a fresh `HOME`, so `~/.privateer` is never touched. `$READMECHECK_BIN` is a built copy of the demo plugin, `$TOUR_DIR` is this repository, and Go's module cache is shared so a lesson that builds does not download everything again. Lessons that need the network (`pvtr info`, installing the scanner) can fail offline.

## Windows

`verify.py` on Windows runs each command with `pwsh` (PowerShell 7), in a temporary `HOME` and `USERPROFILE`. The usual differences: a heredoc becomes a here-string (`@' ... '@ | Set-Content file`), `$?` becomes `$LASTEXITCODE`, and a plugin binary needs `.exe`. CI runs the lessons that have a `windows` object on `windows-latest`. A failure there is shown on the page but does not fail the run yet.

## What the checks cannot do

They prove the command runs and prints what the lesson says. They cannot tell whether the explanation around it is good. A person has to read it, ideally a person who has never used pvtr.
