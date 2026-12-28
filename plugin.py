"""Build the readme-check plugin once, for lessons that install it.

It runs the same command the lesson shows (go build -o <file> ./readme-check from the
top folder of this repository), so a change that breaks that command fails here too.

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
    out = os.path.join(tempfile.mkdtemp(prefix="tour-plugin-"), "readme-check.exe" if os.name == "nt" else "readme-check")
    try:
        p = subprocess.run(["go", "build", "-o", out, "./readme-check"], cwd=here, capture_output=True, text=True, timeout=900)
    except FileNotFoundError:
        raise RuntimeError("Go is not installed; the readme-check lessons need it to build the plugin")
    if p.returncode:
        raise RuntimeError("go build failed: " + (p.stdout + p.stderr).strip()[-300:])
    _built["path"] = out
    return out


def needs_plugin(lessons):
    return any("READMECHECK_BIN" in l.get("prep", "") for l in lessons)


def go_env(env, here):
    """Lessons run with a throwaway HOME, which would make Go download every module again.
    Point Go's caches at the real ones, and tell lessons where this repository is ($TOUR_DIR)."""
    env["TOUR_DIR"] = here
    try:
        for k in ("GOMODCACHE", "GOCACHE", "GOTOOLCHAIN"):
            v = os.environ.get(k) or subprocess.run(["go", "env", k], capture_output=True, text=True).stdout.strip()
            if v:
                env[k] = v
    except FileNotFoundError:
        pass
    return env
