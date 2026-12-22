"""PreToolUse hook (decision 98): an edit to a file that guards the project waits for a person.

The agent may change code on its own, but not what checks it: the workflows, the cloud and
cluster code, the admission and signing rules, the ruleset script, the push hook, these hooks
and any Claude Code settings file. An edit to one of those asks a person first. A shell call that
would approve, merge, post a status or change a ruleset or environment is refused. A shell command
that names one of those files and looks like it writes asks too. These checks are guesses about
text, so the boundary is GitHub's (the required checks, the agent's App without the workflows
permission, a person's approval), and it holds only where the agent runs without the person's
own GitHub login (docs/runbooks/coding-agent.md).

Claude Code sends the tool call as JSON on stdin; this prints the decision as JSON on stdout.
"""

import json
import os
import posixpath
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
# Calls that would let the agent pass a gate meant for a person, if it held the person's GitHub
# login: approving a pull request, approving a deployment (the model-evals key), posting a status
# or check run (a required check's name), or changing a ruleset or environment. Refused outright.
GATES = re.compile(
    r"\bgh\s+pr\s+review\b[^|;&]*\s(-a|--approve)\b"
    r"|\bgh\s+api\b[^|;&]*(/reviews\b|pending_deployments|/statuses/|/check-runs|rulesets"
    r"|/environments/|/merge\b)",
    re.IGNORECASE,
)
# The harness's own settings, wherever they are: the user's ones can switch hooks off.
SETTINGS = re.compile(r"(^|/)\.claude/settings(\.local)?\.json$", re.IGNORECASE)


def relative(path: str, root: str) -> str:
    """The path from the repo's root, with forward slashes and no leading ./"""
    path = posixpath.normpath(path.replace("\\", "/"))
    root = posixpath.normpath(root.replace("\\", "/")) if root else ""
    if root and path.lower().startswith(root.lower() + "/"):
        path = path[len(root) + 1 :]
    return path


def guarded(path: str) -> str | None:
    """The guarded entry that covers this path, or None."""
    lower = path.lower()  # Windows and macOS don't care about case, so neither does this
    for entry in GUARDED:
        if lower == entry.lower() or (entry.endswith("/") and lower.startswith(entry.lower())):
            return entry
    if SETTINGS.search(path):
        return ".claude/settings.json"
    return None


def refuse(call: dict[str, object]) -> str | None:
    """Why this tool call is refused outright, or None."""
    args = call.get("tool_input")
    if call.get("tool_name") in SHELLS and isinstance(args, dict):
        command = args.get("command")
        if isinstance(command, str) and GATES.search(command):
            return "approving, merging, posting a check or changing a ruleset is a person's job"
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
            text = command.replace("\\", "/").lower()
            for entry in GUARDED:
                if entry.rstrip("/").lower() in text:
                    return f"this command may change {entry}, which guards the project"
    return None


def answer(decision: str, reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }))  # fmt: skip


def main() -> int:
    # A guard that breaks asks rather than lets the call through.
    try:
        call = json.load(sys.stdin)
        if not isinstance(call, dict):
            raise TypeError("not a tool call")
        root = os.environ.get("CLAUDE_PROJECT_DIR") or str(call.get("cwd") or "")
        if reason := refuse(call):
            answer("deny", reason)
        elif reason := decide(call, root):
            answer("ask", reason)
    except Exception as error:  # noqa: BLE001 - any failure falls back to asking
        answer("ask", f"The edit guard couldn't check this call ({type(error).__name__})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
