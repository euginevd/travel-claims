"""PreToolUse hook (decision 98): an edit to a file that guards the project waits for a person.

The agent may change code on its own, but not what checks it: the workflows, the cloud and
cluster code, the admission and signing rules, the ruleset script, the push hook and these
hooks. An edit to one of those asks the user first, in every permission mode. A shell command
that names one of those files and looks like it writes asks too; that check is a guess, so the
real boundary stays in GitHub: the required checks, the agent's own identity without the
workflows permission, and a person's approval on its pull requests.

Claude Code sends the tool call as JSON on stdin; this prints the decision as JSON on stdout.
"""

import json
import os
import re
import sys

# Paths relative to the repo, with forward slashes; a prefix ending in / covers a folder.
GUARDED = (
    ".github/",
    ".claude/",
    ".lefthook/",
    "lefthook.yml",
    "infra/",
    "deploy/",
    "scripts/protect-main.sh",
    "scripts/verify-release.sh",
    "scripts/release-digests.sh",
    "scripts/k8s-release.sh",
    "scripts/agent-as.sh",
    "AGENTS.md",
)
EDITS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELLS = {"Bash", "PowerShell"}
# Shell words that change a file. A command that names a guarded path and uses one of these asks.
WRITES = re.compile(
    r"(>|\btee\b|\bsed\b[^|;&]*\s-i|\bperl\b[^|;&]*\s-i|\bmv\b|\bcp\b|\brm\b|\bln\b|\btruncate\b"
    r"|\bchmod\b|\bdd\b|\binstall\b|\bpatch\b|\bgit\s+(checkout|restore|apply|am|mv|rm|reset)\b"
    r"|\bpython[0-9.]*\b|\bnode\b|\bpwsh\b|\bpowershell\b|Set-Content|Out-File|Add-Content)"
)
# Redirections that write nowhere, left out before looking for writes.
NOWHERE = re.compile(r"[0-9]*>>?\s*/dev/null|[0-9]*>&[0-9]")


def relative(path: str, root: str) -> str:
    """The path from the repo's root, with forward slashes and no leading ./"""
    path = path.replace("\\", "/")
    root = root.replace("\\", "/").rstrip("/")
    if root and path.lower().startswith(root.lower() + "/"):
        path = path[len(root) + 1 :]
    while path.startswith("./"):
        path = path[2:]
    return path


def guarded(path: str) -> str | None:
    """The guarded entry that covers this path, or None."""
    for entry in GUARDED:
        if path == entry or (entry.endswith("/") and path.startswith(entry)):
            return entry
    return None


def decide(call: dict[str, object], root: str) -> str | None:
    """Why this tool call needs a person, or None when it doesn't."""
    tool = call.get("tool_name")
    args = call.get("tool_input")
    if not isinstance(args, dict):
        return None
    if tool in EDITS:
        target = args.get("file_path") or args.get("notebook_path")
        if isinstance(target, str) and (entry := guarded(relative(target, root))):
            return f"{entry} guards the project: a person approves every change to it"
    if tool in SHELLS:
        command = args.get("command")
        if isinstance(command, str) and WRITES.search(NOWHERE.sub(" ", command)):
            text = command.replace("\\", "/")
            for entry in GUARDED:
                if entry.rstrip("/") in text:
                    return f"this command may change {entry}, which guards the project"
    return None


def main() -> int:
    try:
        call = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(call, dict):
        return 0
    root = os.environ.get("CLAUDE_PROJECT_DIR") or str(call.get("cwd") or "")
    reason = decide(call, root)
    if reason:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": reason,
            }
        }))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
