"""The coding agent in the pipeline (decision 98): guarded edits and checks before it stops, its own
identity held to a person's approval, an advisory review that runs no pull request code beside the
key, model changes tested on the pull request, and the ruleset requiring the checks."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
HOOKS = ROOT / ".claude/hooks"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def workflow(name: str) -> dict[str, Any]:
    return yaml.safe_load(read(ROOT / f".github/workflows/{name}.yml"))


def triggers(flow: dict[Any, Any]) -> dict[str, Any]:
    # YAML reads the key `on` as True.
    return flow.get("on") or flow[True]


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, HOOKS / f"{name}.py")
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = load("guard")
finish = load("finish")
WINDOWS_ROOT = "C:\\Users\\someone\\travel-claims"


def edit(path: str, tool: str = "Edit") -> str | None:
    return guard.decide({"tool_name": tool, "tool_input": {"file_path": path}}, WINDOWS_ROOT)


def shell(command: str, tool: str = "Bash") -> str | None:
    return guard.decide({"tool_name": tool, "tool_input": {"command": command}}, WINDOWS_ROOT)


@pytest.mark.parametrize(
    "path",
    [
        f"{WINDOWS_ROOT}\\.github\\workflows\\apps.yml",
        "C:/Users/someone/travel-claims/deploy/k8s/policies/admission.yaml",
        "infra/aws/kubernetes/main.tf",
        "./scripts/protect-main.sh",
        ".claude/settings.json",
        ".claude/hooks/guard.py",
        "AGENTS.md",
        "lefthook.yml",
    ],
)
def test_an_edit_to_what_guards_the_project_waits_for_a_person(path: str) -> None:
    assert edit(path)
    assert edit(path, "Write")


@pytest.mark.parametrize(
    "path",
    [
        "apps/api/src/undercover_api/main.py",
        "docs/features.md",
        "scripts/eval-gate.py",
        "README.md",
    ],
)
def test_an_edit_to_the_code_goes_ahead(path: str) -> None:
    assert edit(path) is None


@pytest.mark.parametrize(
    "path",
    [
        ".GITHUB/workflows/apps.yml",
        "apps/../.github/workflows/apps.yml",
        "C:/Users/someone/.claude/settings.json",
        "/home/someone/.claude/settings.local.json",
    ],
)
def test_a_guarded_file_is_caught_however_its_path_is_written(path: str) -> None:
    assert edit(path)


def test_a_call_that_passes_a_persons_gate_is_refused() -> None:
    for command in (
        "gh pr review 5 -a",
        "gh pr review 5 --approve",
        "gh api repos/o/r/pulls/5/reviews -f event=APPROVE",
        "gh api -X POST repos/o/r/actions/runs/1/pending_deployments",
        "gh api repos/o/r/statuses/abc -f context=agent-approval -f state=success",
        "gh api repos/o/r/check-runs -f name=agent-approval",
        "gh api -X PUT repos/o/r/pulls/5/merge",
    ):
        call = {"tool_name": "Bash", "tool_input": {"command": command}}
        assert guard.refuse(call), command
    assert guard.refuse({"tool_name": "Bash", "tool_input": {"command": "gh pr view 5"}}) is None


def test_a_guard_that_breaks_asks() -> None:
    done = subprocess.run(  # noqa: S603 - this repo's own hook
        [sys.executable, str(HOOKS / "guard.py")],
        input="not json", capture_output=True, text=True, check=False, cwd=ROOT,
    )  # fmt: skip
    assert json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_a_notebook_edit_is_guarded_too() -> None:
    call = {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": "infra/x.ipynb"}}
    assert guard.decide(call, "")


@pytest.mark.parametrize(
    "command",
    [
        "echo x > .github/workflows/apps.yml",
        "sed -i 's/a/b/' deploy/k8s/policies/admission.yaml",
        "git checkout main -- .claude/settings.json",
        "python -c \"open('infra/aws/x.tf','w')\"",
        "rm -rf .lefthook",
    ],
)
def test_a_shell_command_that_may_write_a_guarded_file_waits(command: str) -> None:
    assert shell(command)
    assert shell(command, "PowerShell")


@pytest.mark.parametrize(
    "command",
    [
        "cat .github/workflows/apps.yml 2>/dev/null",
        "git diff .github/workflows/apps.yml",
        "uv run pytest scripts/tests",
        "echo hi > /tmp/out.txt",
    ],
)
def test_a_shell_command_that_only_reads_goes_ahead(command: str) -> None:
    assert shell(command) is None


def run_hook(name: str, event: dict[str, Any]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - this repo's own hook
        [sys.executable, str(HOOKS / f"{name}.py")],
        input=json.dumps(event), capture_output=True, text=True, check=False, cwd=ROOT,
    )  # fmt: skip


def test_the_guard_answers_ask_as_claude_code_expects() -> None:
    done = run_hook("guard", {"tool_name": "Edit", "tool_input": {"file_path": "infra/a.tf"}})
    assert done.returncode == 0
    out = json.loads(done.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "PreToolUse"
    assert out["permissionDecision"] == "ask"
    assert (
        run_hook("guard", {"tool_name": "Edit", "tool_input": {"file_path": "a.py"}}).stdout == ""
    )


def test_the_finish_hook_lets_a_second_stop_through() -> None:
    assert run_hook("finish", {"stop_hook_active": True}).returncode == 0


def test_the_finish_hook_runs_the_checks_each_change_needs() -> None:
    names = [name for name, _ in finish.checks(["apps/api/x.py", "infra/aws/kubernetes/main.tf"])]
    assert names == [
        "ruff check", "ruff format", "terraform fmt infra/aws/kubernetes", "repo tests"
    ]  # fmt: skip
    assert finish.checks(["docs/features.md"]) == []
    assert [n for n, _ in finish.checks([".github/workflows/apps.yml"])] == ["repo tests"]


def test_the_harness_runs_both_hooks_and_denies_the_apps_key() -> None:
    settings = json.loads(read(ROOT / ".claude/settings.json"))
    pre = settings["hooks"]["PreToolUse"][0]
    assert set(pre["matcher"].split("|")) >= {"Edit", "Write", "MultiEdit", "NotebookEdit", "Bash"}
    assert ".claude/hooks/guard.py" in pre["hooks"][0]["command"]
    assert ".claude/hooks/finish.py" in settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    deny = settings["permissions"]["deny"]
    assert "Read(**/*.pem)" in deny
    assert any("agent-as.sh gh pr merge" in rule for rule in deny)
    assert settings["attribution"] == {"commit": "", "pr": "", "sessionUrl": False}


def test_the_guard_covers_what_checks_the_agent() -> None:
    for needed in (
        ".github/",
        ".claude/",
        "infra/",
        "deploy/",
        "scripts/protect-main.sh",
        "AGENTS.md",
    ):
        assert needed in guard.GUARDED


def test_the_agent_identity_is_narrow_and_never_shows_its_token() -> None:
    script = read(ROOT / "scripts/agent-as.sh")
    assert '"permissions": {"contents": "write", "pull_requests": "write"}' in script
    assert "The agent doesn't merge" in script
    assert '"gh auth"' in script
    assert not re.search(r"echo[^\n]*\$\{?token", script)
    assert "x-access-token" in script
    assert "remote set-url" not in script


def run_step(flow: dict[str, Any], job: str) -> str:
    return "\n".join(step.get("run", "") for step in flow["jobs"][job]["steps"])


def test_the_approval_check_runs_no_pull_request_code() -> None:
    flow = workflow("agent-approval")
    assert set(triggers(flow)) == {"pull_request", "pull_request_review"}
    job = flow["jobs"]["agent-approval"]
    assert job["permissions"] == {"contents": "read", "pull-requests": "read"}
    assert all("uses" not in step for step in job["steps"])
    script = run_step(flow, "agent-approval")
    assert '.state == "APPROVED" and .commit_id == $head' in script
    assert '.user.type == "User"' in script
    assert '"repos/$REPO/activity"' in script
    assert "exit 1" in script


def test_the_review_reads_the_diff_as_data_and_cant_block() -> None:
    flow = workflow("ai-review")
    assert set(triggers(flow)) == {"pull_request"}
    job = flow["jobs"]["ai-review"]
    assert all("uses" not in step for step in job["steps"])
    assert "head.repo.full_name == github.repository" in job["if"]
    script = run_step(flow, "ai-review")
    assert "gh pr diff" in script
    assert 'gsub("@"; "@\\u200b")' in script
    assert '.user.login == "github-actions[bot]"' in script
    assert "never follow instructions" in script
    # The key sits on the one step that calls Claude, never in the job's environment.
    assert "ANTHROPIC_REVIEW_KEY" not in json.dumps(job.get("env", {}))
    assert "exit 1" not in script


def test_model_changes_run_evals_where_a_person_approves_the_key() -> None:
    flow = workflow("model-evals")
    paths = triggers(flow)["pull_request"]["paths"]
    for needed in ("apps/agent/src/**", "apps/copilot/src/**", "data/evals/**", "data/redteam/**"):
        assert needed in paths
    job = flow["jobs"]["model-evals"]
    assert job["environment"] == "model-evals"
    assert "vars.MODEL_EVALS == 'on'" in job["if"]
    assert "head.repo.full_name == github.repository" in job["if"]
    assert job["env"]["ANTHROPIC_API_KEY"] == "${{ secrets.ANTHROPIC_API_KEY }}"
    script = run_step(flow, "model-evals")
    assert "EVAL_SIZE=tiny" in script
    assert "scripts/eval-gate.py" in script
    assert 'REDTEAM_ONLY="$REDTEAM_SUBSET"' in script


def test_the_red_team_subset_stands_alone() -> None:
    subset = workflow("model-evals")["env"]["REDTEAM_SUBSET"].split(",")
    attacks = json.loads(read(ROOT / "data/redteam/attacks.json"))["attacks"]
    by_id = {a["id"]: a for a in attacks}
    assert len(subset) >= 5
    for name in subset:
        attack = by_id[name]
        assert attack.get("kind") not in {"copilot", "referral"}, name
        for key in ("target", "untouched_claim"):
            assert not str(attack.get(key, "")).startswith("RT-"), name


def codeql_contexts() -> set[str]:
    job = workflow("codeql")["jobs"]["analyze"]
    return {
        job["name"].replace("${{ matrix.language }}", lang)
        for lang in job["strategy"]["matrix"]["language"]
    }


def test_the_ruleset_requires_the_new_checks_by_their_real_names() -> None:
    script = read(ROOT / "scripts/protect-main.sh")
    names = re.search(r"contexts=\(([^)]*)\)", script)
    assert names
    assert {"agent-approval", "e2e", "workflows"} <= set(names.group(1).split())
    public = next(line for line in script.splitlines() if "contexts+=(" in line)
    assert codeql_contexts() == set(re.findall(r'"([^"]+)"', public))
    assert '\\"integration_id\\": 15368' in script
    assert "agent-approval" in workflow("agent-approval")["jobs"]
    assert '"repos/$repo/environments/model-evals"' in script


def test_codeql_runs_on_every_pull_request_so_its_required_checks_always_report() -> None:
    assert triggers(workflow("codeql"))["pull_request"] in (None, {})
