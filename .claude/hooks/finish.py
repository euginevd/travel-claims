"""Stop hook (decision 98): before the agent says it's done, the fast checks on what it changed.

What this branch changes against main, committed or not: ruff on Python, terraform fmt on
Terraform, and the repo's own tests in scripts/tests when a workflow, policy, script or the
cloud code changed. A failure goes back to the agent (exit 2) to fix before it stops; a tool
that isn't installed is skipped and named. A second stop in a row isn't held, so the agent can
always report a check it can't fix. The full checks still run in CI on the pull request.
"""

import json
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

# Changes under these run the repo's own tests (scripts/tests).
POLICY = (".github/", "deploy/", "infra/", "scripts/", ".claude/", "AGENTS.md", "docs/decisions/")
OUTPUT_LIMIT = 3000


def run(command: Sequence[str]) -> tuple[int, str]:
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False)  # noqa: S603 - fixed commands
    return done.returncode, (done.stdout + done.stderr).strip()


def changed() -> list[str]:
    """Files this branch changes against main (falling back to HEAD), plus new untracked ones."""
    base = "origin/main"
    if run(["git", "rev-parse", "--verify", "--quiet", base])[0] != 0:
        base = "HEAD"
    merge_base = run(["git", "merge-base", base, "HEAD"])
    since = merge_base[1] if merge_base[0] == 0 else "HEAD"
    files = set(run(["git", "diff", "--name-only", since])[1].splitlines())
    files |= set(run(["git", "ls-files", "--others", "--exclude-standard"])[1].splitlines())
    return sorted(f for f in files if f and Path(f).is_file())


def checks(files: list[str]) -> list[tuple[str, list[str]]]:
    """The commands to run for these files, each with a name."""
    found: list[tuple[str, list[str]]] = []
    python = [f for f in files if f.endswith(".py")]
    if python:
        found.append(("ruff check", ["uv", "run", "--quiet", "ruff", "check", *python]))
        found.append(
            ("ruff format", ["uv", "run", "--quiet", "ruff", "format", "--check", *python])
        )
    folders = sorted({f.rsplit("/", 1)[0] for f in files if f.endswith((".tf", ".tftest.hcl"))})
    if folders:
        found.extend(
            (f"terraform fmt {d}", ["terraform", f"-chdir={d}", "fmt", "-check", "-recursive"])
            for d in folders
        )
    if any(f.startswith(POLICY) for f in files):
        found.append(
            (
                "repo tests",
                ["uv", "run", "--quiet", "pytest", "-q", "-x", "--no-cov", "scripts/tests"],
            )
        )
    return found


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    if isinstance(event, dict) and event.get("stop_hook_active"):
        return 0
    failures: list[str] = []
    skipped: list[str] = []
    for name, command in checks(changed()):
        if shutil.which(command[0]) is None:
            skipped.append(f"{name} ({command[0]} isn't installed)")
            continue
        code, output = run(command)
        if code != 0:
            failures.append(f"{name} failed:\n{output[-OUTPUT_LIMIT:]}")
    if skipped:
        print("Skipped: " + "; ".join(skipped), file=sys.stderr)
    if failures:
        print("Fix these before you stop:\n\n" + "\n\n".join(failures), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
