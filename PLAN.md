# Tour of Privateer: plan

Written for my LFX Mentorship application (Privateer Mentorship Project: Tutorial Platform). Everything under "What I found" was reproduced against a pvtr build from main between 2026-12-06 and 2026-12-23.

## 1. Where things stand
The Privateer site already has a first-run tutorial, a "Build a plugin" guide and a reference section. What is missing is a guided path with one idea per step and checkpoints, and a way to keep it correct as pvtr changes.

The site follows the Diátaxis layout (`tutorials/`, `how-to/`, `reference/`, `explanation/`), and `tutorials/` holds one page today, `first-run.md`. The Tour extends that section: each topic is a tutorial in the same style, and `first-run.md` stays the first stop.

## 2. What I found
| Where | Problem | Status |
|---|---|---|
| Build a plugin, step 6 | `--target my-target`, but the generated config defines `myService1` | Reported by Yashika0724 (site#32); fix PR site#33 open |
| `debug` command | A failed run exits 0 | privateer-sdk#671. A maintainer pointed to the open draft #328, which already changes this path. I tried #328 on current main: it makes `debug` exit 1 on a failed check and 3 on an error, but it no longer compiles after a rebase (a missing `os` import) |
| Build a plugin, step 1 and the CLI reference | Says a generated plugin ships no `go.sum`; it does (the generator runs `go mod tidy`). Also missing: a git and network prerequisite, and a note that a fresh scaffold reports `Not Run` / `Not implemented` | I listed these in a comment on site#32; fix PR site#45 open |
| First-run tutorial (pvtr#442) | Needed a plugin newer than 0.33.2, which did not exist. The scanner was built on SDK 1.34.1 and `PVTR_VARS_<KEY>` arrived in 1.35.0 | Fixed in scanner 0.34.0 |
| `init`, `doctor`, `config validate` (added Dec 10) | Not mentioned on the site's main branch | site#35 (open, by another contributor) covers `init` and `config validate` |
| Lesson 6 of my prototype | `pvtr run` with no config changed from exit 5 to exit 4 between my builds of Dec 16 and Dec 17 | Caught by the check; lesson updated |
| `pvtr run` exit codes | The only list was a comment in a test script, and it stopped at 4. Two rows of my first draft went stale as main changed | Documented in pvtr#407, merged on 2026-12-21 (issue #707) |
| `--silent` on `pvtr run` | Both the controlling-output page and the CLI reference say it suppresses output; in v0.26.0 and v0.27.0 it does nothing | Fix PR site#44 open |
| Exit codes for a plugin that is not installed | `uninstall` and `verify` exit 1, `outdated` and `update` exit 4 | Reported as pvtr#708; a maintainer moved it to the SDK. Fixed in privateer-sdk#703 (issue #702), merged on 2026-12-21: both now exit 4 |
| `install` and `uninstall` usage mistakes | `install` with no coordinate, `install not-a-coordinate`, `uninstall acme/missing@` and a few more exit 1, while `info` and `outdated` exit 4 for the same kind of mistake | Reported as privateer-sdk#712, waiting for maintainer agreement |
| `--test-suites` / `-t` and the `test-suites` config key | The CLI reference, the configuration reference and the glossary describe them as choosing which suites run. In v0.27.0 and main the flag is deprecated and does nothing, and the config key is ignored (a failing check still fails with `test-suites: ["no-such-suite"]`) | Found on 2026-12-23, not yet reported |

A static check (`docs_check.py`) found no wrong commands or flags among the 48 `pvtr` commands in the site docs on 2026-12-17. The problems above are ones where the command exists but means something different, which only running the steps finds.

**Version data.** `version_matrix.py` tests every documented `pvtr` line against four release builds (v0.24.3 to v0.27.0). Results are in [version-matrix.md](version-matrix.md): 47 of 48 lines work in every release, `pvtr info` needs 0.26.0, and 8 of the 19 commands in v0.27.0 (init, config, doctor, outdated, search, uninstall, verify, update) are never mentioned. This is the data behind a "since vX" tag on each docs line.

## 3. Topic 1 draft: run plugins with the CLI (about 11 steps)
version, info, doctor, init, install a plugin, validate, set a variable (token from the environment), run, read the results file, read one control, exit codes. Then a last step that runs it in GitHub Actions. Ten lessons now exist in the prototype and pass: the first six, then installing the real scanner, what it says without a token, and a first result with no token (the `readme-check/` plugin fails with no `README.md` and passes once you create one; idea from Harsh Popat in the Privateer Slack). Running the real scanner with your own token is shown in the site's first-run tutorial and is not part of the prototype, because the Tour should never ask for a token.

## 4. Topic 2 draft: build plugins with the SDK (about 13 steps)
generate-plugin, build the scaffold, read the layout, write the loader, write one step, bind it, return the right result for missing data, a table test, debug mode, install --local, run under pvtr, declare a catalog by coordinate, publish overview. The guide has all of this today. The work is splitting it into single ideas and checking each one.

## 5. How lessons are checked
Each lesson has its commands, an expected exit code, expected output fragments and a throwaway `HOME`. In the real Tour this runs in CI on every change and on a schedule against the latest pvtr and plugin releases, and a failure opens an issue. Lessons that need the network or the hub are marked, and I would start with the offline ones.

## 6. Design questions, short answers
- **Bite size:** one idea and about five minutes per step. The exact counts are settled in the week-6 review, after real beginners try a draft.
- **Interactivity:** copy-and-paste steps with exact expected output work anywhere. A devcontainer with pvtr preinstalled can offer zero setup. I would skip a hosted sandbox: plugins need the network and signed installs, and I do not think that is worth running for 12 weeks.
- **Idioms:** taken from the plugin guide and the reference scanner. I would ask you to correct my list in week 4.
- **Staying current:** the checks above.

## 7. Weeks (Jan 18 to Apr 9, evaluations Feb 26 and Apr 16)
| Weeks | Work |
|---|---|
| 1-2 | Use Privateer as a beginner: run plugins, keep a friction log, make a first contribution |
| 3-4 | Build a plugin end to end, write up the idioms, mentors correct the list |
| 5-6 | Design: outline both topics, sample steps, two review rounds, approved by Feb 26 |
| 7-8 | Write every step and check it against current releases |
| 9-11 | Build the Tour, test it with beginners from CNCF Community Peshawar and UET, fix what they hit |
| 12 | Publish, write a maintainer guide, present to the community |

## 8. Risks
- A Codespace may not suit pvtr, so the copy-and-paste baseline has to stand without it.
- Releases move fast (pvtr went from 0.24 to 0.26 in about a month). That is what the checks are for.
- Checks that need the network are flaky, so offline and online checks are kept separate.
- I have not tested any of this on real beginners yet. Weeks 5-6 and 9-11 exist for that.
