# readme-check

A tiny pvtr plugin for the Tour of Privateer. It needs no token and no cloud account, so a beginner can see a failed result, fix it and see it pass in a couple of minutes. The idea came from Harsh Popat in the Privateer Slack: a plugin that checks whether a README exists.

It has one requirement, `DEMO-DOC-01.01`: the target folder must contain a file named `README.md`. It is built on the scaffold from `pvtr generate-plugin`. The only code I wrote is the loader (`data/data_collection.go`), the step `ReadmeExists` (`evaluation_plans/reusable_steps/steps.go`) and the one-requirement catalog (`readme-demo.catalog.yaml`).

## Try it

You need pvtr and Go. From this folder:

```bash
go build -o readme-check .
pvtr install --local ./readme-check      # installs as local/readme-check
mkdir my-project
```

Save this as `config.yml`:

```yaml
targets:
  my-project:
    plugin: local/readme-check
    policy:
      catalogs: [readme-demo]
      applicability: [basic]
    vars:
      path: ./my-project
```

Then:

```bash
pvtr config validate
pvtr run -l info                         # fails: there is no README yet
echo "# My project" > my-project/README.md
pvtr run -l info                         # passes
```

## What I saw

pvtr v0.27.0 and SDK v1.38.2, on 2026-12-21. The first run exits 1:

```
[ERROR] DEMO-DOC-01.01: no README.md in ./my-project. Create one, then run again.
[ERROR] > my-project_readme-demo: 0 Passed, 0 Warnings, 1 Failed, 0 Not Applicable, 1 Possible
[WARN]  Unexpected exit from my-project with no error or success
```

After creating `my-project/README.md`, the second run exits 0:

```
[INFO]  DEMO-DOC-01.01: found my-project/README.md
[INFO]  > my-project_readme-demo: 1 Passed, 0 Warnings, 0 Failed, 0 Not Applicable, 1 Possible
[INFO]  Plugin for my-project completed successfully
```

The `Unexpected exit ... with no error or success` warning on the failed run is a known wording problem in the SDK (privateer-sdk#311). It does not mean the plugin broke.

## How it was generated

```bash
pvtr generate-plugin --source-path readme-demo.catalog.yaml \
  --service-name ReadmeCheck --organization HamidKhan1001 --output-dir readme-check/
```

This is a teaching prototype, not a published plugin. It is unofficial and not part of the Privateer project.
