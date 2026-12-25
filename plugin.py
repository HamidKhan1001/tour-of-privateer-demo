"""Build the readme-check plugin once, for lessons that install it.

A lesson's hidden "prep" step may use $READMECHECK_BIN. The binary is built from
readme-check/ with the Go that is on PATH, against the SDK version pinned in
readme-check/go.mod. It is not built against pvtr main, so a lesson that runs it
also checks that an older-SDK plugin still works with the current pvtr.
"""
import os, subprocess, tempfile

_built = {}


def readme_check_bin(here):
    """Return the path to a freshly built readme-check binary, or raise RuntimeError."""
    if "path" in _built:
        return _built["path"]
    src = os.path.join(here, "readme-check")
    out = os.path.join(tempfile.mkdtemp(prefix="tour-plugin-"), "readme-check")
    try:
        p = subprocess.run(["go", "build", "-o", out, "."], cwd=src, capture_output=True, text=True, timeout=900)
    except FileNotFoundError:
        raise RuntimeError("Go is not installed; the readme-check lessons need it to build the plugin")
    if p.returncode:
        raise RuntimeError("go build failed: " + (p.stdout + p.stderr).strip()[-300:])
    _built["path"] = out
    return out


def needs_plugin(lessons):
    return any("READMECHECK_BIN" in l.get("prep", "") for l in lessons)
