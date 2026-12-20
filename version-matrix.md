# Which pvtr release does each documented command need?

Run on 2026-12-20 against the Privateer site docs (privateerproj/site, main at c83d874, 13 Dec) and four pvtr builds made from the release tags v0.24.3, v0.25.0, v0.26.0 and v0.27.0. Reproduce with:

    python3 version_matrix.py <site>/content 0.24.3=<pvtr-0.24.3> 0.25.0=<pvtr-0.25.0> 0.26.0=<pvtr-0.26.0> 0.27.0=<pvtr-0.27.0>

Only `pvtr <command> --help` is run.

## The 48 command lines in the docs

| First release whose help knows the line | Lines |
|---|---|
| v0.24.3 (the oldest I tested) | 47 |
| v0.26.0 | 1: `pvtr info` (how-to/install.md:157) |
| none | 0 |

One line stops matching in v0.27.0: `pvtr run -c config.yml --silent` (how-to/control-output.md:25, also reference/cli.md:41). The flag is now hidden and deprecated. It is accepted but has never had an effect: v0.26.0 prints the same output with and without it, and the v0.27.0 release notes say so too. The docs still say it suppresses output.

## Commands pvtr gained, and whether the site mentions them

| Added in | Commands | Not mentioned as `pvtr <command>` on the site |
|---|---|---|
| v0.24.3 (10 commands) | benchmark, env, generate-plugin, install, list, login, logout, publish, run, version | none |
| v0.25.0 | config, init | config, init |
| v0.26.0 | doctor, info, outdated, search, uninstall, verify | doctor, outdated, search, uninstall, verify |
| v0.27.0 | update | update |

Open site PR #35 covers `init` and `config validate`. I have not checked whether other open PRs cover the rest.

## What this can and cannot tell you

- It is based on `--help`, so a flag that a release accepts but hides counts as missing.
- It tests four releases. Earlier ones are not covered.
- "Not mentioned" is a text search for `pvtr <command>`. A page could describe a command without using that exact text.
- It shows that a command exists, not that the docs describe it correctly. Step 6 of build-a-plugin is the example: every command in it exists, and the step still fails.

## Why it matters for the Tour

pvtr went from 10 to 19 commands in three releases. A tag like "introduced in v0.26.0" on a docs line could be checked by this script on each release.
