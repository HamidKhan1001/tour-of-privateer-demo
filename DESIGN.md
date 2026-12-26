# From this prototype to a Tour of Privateer

A draft for discussion with the mentors. It says what the prototype shows, what it does not, the choices I see for the platform, which one I would pick, and what I do not know. Items marked **Open** are questions for Eddie and Jason, not decisions.

## What the prototype shows, and what it does not

It shows that a lesson can be data (command, exit code, expected output) and that a script can run every lesson against a real pvtr, so a lesson that stops being true fails in CI before a beginner reaches it. It also runs the site's own first-run tutorial the same way. Fourteen lessons pass against pvtr built from `main`; one of ten tutorial steps currently disagrees with what pvtr prints. The page lists exactly which ([Evidence](https://hamidkhan1001.github.io/tour-of-privateer-demo/#evidence)).

It does not show:

- **Real beginners.** Nobody who is new to pvtr has used it yet. Everything about pacing and wording is my guess until someone does.
- **Execution in the browser.** The new replay box prints output captured from a real run. It does not run anything.
- **More than one topic.** All lessons are about running plugins with the CLI. The plugin-building topic is only touched by lessons 13 and 14.
- **Every system.** The main CI run is Linux, I tried it on macOS, and a `windows-latest` job runs PowerShell 7 versions of all 14 lessons. Windows PowerShell 5.1, `cmd` and other Linux distributions are untested.
- **Lessons that need a real token.** CI cannot run a scan with a personal token, so those lessons show the error you get without one, and the site tutorial check uses the temporary token GitHub Actions provides.

## Fit with the site's Diátaxis plan

The site's [restructure notes](https://github.com/privateerproj/site/blob/main/docs/diataxis-restructure.md) already set out how tutorials should look, and I tried to follow them.

- **A tutorial has to work as written.** The notes call `first-run.md` as it stood a page that "fails as written". The checks here run that page and every lesson on a schedule, so "works as written" is tested, not hoped for (D4, D5).
- **The learner opens a result and reads one control.** Lesson 11 does that with a result file (D5).
- **Gap pages one at a time, never stubs** (D7). I stopped at 15 lessons. The 15th ("When the tool is the thing that is wrong") was added because a contributor who had just done the install-to-first-result path said that was the part that cost them most, and it is built on a real open issue (pvtr#643). I would add more only on evidence like that, from beginners or maintainers.
- **Facts verified against source and a real run** (D8). The "Phase 0" table in those notes was built by hand on 2026-11-13. The checks repeat that kind of verification on every change.
- **`build-a-plugin` becomes a tutorial "only when a bundled sample catalog ships, so the walk is guaranteed to succeed"** (D6). Lessons 13 and 14 use a small bundled catalog (`readme-check/readme-demo.catalog.yaml`) and run end to end in CI. I do not know whether a catalog like that is what you had in mind. **Open:** would it be useful as the sample catalog, or should it be something else?

## The choices

### 1. How does a learner run things?

| Option | What the learner needs | Cost to run | Keeps lessons correct? | My view |
|---|---|---|---|---|
| A. Copy and paste into their own terminal, with the expected output shown | pvtr installed | None | Yes, `verify.py` checks it | The baseline. Works everywhere pvtr does |
| B. Replay: the page types the command and prints the captured real output | A browser | None | Yes, the output is what CI captured | Cheap, and it gives the feel of trying it. It must say clearly that it is a replay |
| C. Devcontainer or Codespace with pvtr preinstalled | A GitHub account and a browser | Small, on the learner's side | Yes, the same lessons | Good for "zero setup". Optional, I have not tried one with pvtr |
| D. A hosted sandbox that runs commands for the learner | A browser | A server, abuse and rate limits, patching, someone to keep it up for years | Yes | I would not do this. Plugins need the network and signed installs, and the running cost is a burden for a volunteer project |
| E. pvtr compiled to run inside the page | A browser | Engineering time | Yes | I believe plugins run as separate processes, which would make this hard. I have not tested it |

**Proposed:** A and B as the baseline, C as an option once the lessons are settled. **Open:** which of these the maintainers want to own long term.

### 2. Where do lessons live, and in what format?

Today: one `lessons.json` and a Python script that builds one HTML file. That is easy to check and has no dependencies, but it is not how the Privateer site is written.

- **Lessons as Markdown files with front matter inside `privateerproj/site`**, rendered by Hugo. Docs authors would not need a new tool, and the Tour would share the site's look and navigation. The checker would read the same files.
- **A separate app** (this prototype's shape). Easier to experiment with, harder to keep in step with the site.

A first step is already here: `export_site.py` writes a part as a page in the site's own format (`site-format/look-around.md`), and CI runs it through the same checker as the first-run tutorial. It only works for lessons that stand alone, so a real version would need the lesson format to drop hidden setup.

**Proposed:** Markdown with front matter in the site repo, with `verify.py` reading it. The prototype's `lessons_check.py` and `LESSONS.md` are a first version of the author experience. **Open:** whether the Tour should live in the site repo or beside it.

### 3. How does it stay current?

Three checks run on every push and once a day: every lesson, the site's first-run tutorial, and every `pvtr` command in the site docs. Today a failure only turns a status on the page red. For the real Tour I would add:

- an issue opened automatically when a check fails on `main`, so someone sees it who is not looking at a web page;
- a version matrix of which release first knew each command ([version-matrix.md](version-matrix.md) is a start);
- separate offline and online checks, because the hub can be slow: on 25 December, installing the scanner from grc.store took over two minutes in one run. A flaky network must not look like a broken lesson.

What these checks cannot do is tell whether the explanation around the command is good. That needs people.

### 4. How do we know it works for a beginner?

I would not decide this alone. The plan has a design review and an approved outline before content is written, and testing with real beginners from CNCF Community Peshawar and UET before publishing. I would also run an accessibility pass: keyboard use, contrast, reduced motion. The prototype has a skip link and honours reduced motion, but I have not audited it.

## Plan, 18 January to 9 April

This follows the outline in the mentorship listing and my proposal. The weeks are a sketch to be corrected by the mentors.

| Weeks | What | Output |
|---|---|---|
| 1 to 2 | Use Privateer as a newcomer. Friction log. First contribution | Log of every place the docs and the tool disagree, fixed or reported |
| 3 to 4 | Build a plugin end to end. Write down the idioms | A list the maintainers correct |
| 5 to 6 | Design: outline of both topics, sample lessons, two review rounds | Approved outline and format (Open items above settled) |
| 7 to 8 | Write every lesson and check it against current releases | All lessons passing in CI |
| 9 to 11 | Build the platform. Test with beginners. Fix what they hit | Test notes and the fixes |
| 12 | Publish. Maintainer guide. Present to the community | Live Tour, `LESSONS.md` as the guide |

## Risks and unknowns

- Releases move fast. The checks exist for that, but a check can only find what it is told to look for.
- A plugin or the hub changing can break many lessons at once. Pinning versions would hide that; running against the latest shows it. I lean towards the latest, with a clear failure message.
- I do not know how many beginners I can recruit, or how long the maintainers' review rounds take.
- I may be wrong about what the maintainers want the Tour to be. This document is a way to find out early.

## Questions for the maintainers

1. Should the Tour live in the site repo or beside it?
2. Is a replay terminal acceptable, or is real execution expected?
3. Is a devcontainer or Codespace something you would maintain?
4. Which topic first: running plugins, or building them?
5. Is it better for lessons to track the latest release or a pinned one?
