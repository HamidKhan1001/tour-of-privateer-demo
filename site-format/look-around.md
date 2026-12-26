---
title: Look around
description: Check pvtr is there, look a plugin up, and ask pvtr what your setup is missing. Nothing here changes your machine.
weight: 2
---

<!-- Generated from lessons.json by export_site.py. Edit the lesson there and export again. -->

Check pvtr is there, look a plugin up, and ask pvtr what your setup is missing. Nothing here changes your machine. Each step shows the command and what you should see.

You need a macOS or Linux terminal. On Windows, use WSL.

## 1. Install Privateer

Run the install script:

```bash
/bin/bash -c "$(curl -sSL https://raw.githubusercontent.com/privateerproj/pvtr/main/install.sh)"
```

## 2. Is pvtr installed?

pvtr is one binary. Everything else it does, it does through plugins. Check that pvtr is on your path. If you have not installed it yet, install it first (the steps are on this page), because the next command only works after that.

Run:

```bash
pvtr version
```

You should see:

```text
<a version number>
```

If you installed with the install script you'll see a number such as 0.26.0. A build from source prints 'edge'.

## 3. Look up a plugin

Plugins are published on grc.store. pvtr can show you one before you install it. Ask pvtr about the GitHub repo scanner. It shows the latest version and who signed it. Nothing is installed.

Run:

```bash
pvtr info openssf/github-repo
```

You should see:

```text
Plugin:    openssf/github-repo
Hub:       https://hub.grc.store
Latest:    <version>
Signer:    "keyless:https://token.actions.githubusercontent.com#..."
```

Needs network access to grc.store. The versions you see will be newer.

## 4. Ask pvtr what is missing

pvtr doctor checks your setup and tells you the fix for each problem. It changes nothing. Run the checks. On a fresh machine you'll see a few warnings. Each one comes with its fix.

Run:

```bash
pvtr doctor --offline
```

You should see:

```text
[warn] config          no config file found
                       fix: pvtr run needs one: pass --config, or create ./config.yml or ~/.privateer/config.yml
...
2 ok, 3 warnings, 0 failed, 2 skipped.
```

A warning won't stop pvtr from working. A failed check makes pvtr doctor exit 1, so you can use it as a CI step.
