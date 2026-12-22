# 0098. The coding agent in the pipeline: its own identity, guarded edits, and model changes tested

- Area: Delivery
- Date: 2026-12-22

## Context

A coding agent writes most of this repo's changes. Until now it worked as the person who runs it: the same GitHub login, the same rights, and nothing in GitHub to tell its pull requests from theirs. Its harness settings (`.claude/settings.json`) only listed allowed and denied commands. A change to a prompt or a model was tested only when someone ran the quality workflow by hand after a deploy, and nothing reviewed a pull request before the person did. DevSecOps with an AI agent in it means the agent gets the same treatment as any other actor in the pipeline: an identity of its own, least privilege, a person's approval on what it ships, and checks on what it changes.

## Decision

- **Its own identity.** The agent opens and pushes pull requests as a GitHub App (`scripts/agent-as.sh`), not as the person. The App has contents and pull-requests write on this repo only, and no workflows, administration or actions permission, so GitHub refuses a push from it that changes a workflow, and it can't touch the ruleset or a deploy. Each token lasts an hour, is narrowed to this repo, and never prints. Commits it makes are authored by the App, so the history shows which changes were the agent's. Setup is by a person: [the runbook](../runbooks/coding-agent.md).
- **A person approves its work.** The `agent-approval` check, required by the main ruleset, fails on a pull request the App opened or wrote a commit on until a person approves its latest commit. Other pull requests pass it. Its logic sits in the workflow file, which the App can't change.
- **Guarded edits.** A PreToolUse hook (`.claude/hooks/guard.py`) makes an edit to anything that checks the agent wait for a person, in every permission mode: the workflows, the cloud and cluster code, the admission and signing rules, the release and ruleset scripts, the push hook, `AGENTS.md` and the hooks themselves. A shell command that names one of those and looks like it writes asks too.
- **Checks before it stops.** A Stop hook (`.claude/hooks/finish.py`) runs the fast checks on what the branch changes (ruff, `terraform fmt`, and the repo's own tests when a workflow, policy, script or cloud code changed) and sends any failure back to the agent to fix before it says it's done.
- **An advisory AI review.** `ai-review.yml` asks Claude to review each pull request and posts one comment, updated on each push. It never blocks. No code from the pull request runs in it: the diff comes through the API and goes to Claude as data, so the key stays out of the pull request's reach, and the comment can't mention anyone. Off until the `ANTHROPIC_REVIEW_KEY` secret is set.
- **Model changes are tested on the pull request.** A pull request that changes the agent's or the Copilot's code (where the prompts and model settings live), the wording they read, or the evaluation and red-team data runs `model-evals.yml`: the tiny evaluation set against the floors in `data/evals/gate.json` and six red-team attacks (`REDTEAM_ONLY`), on the Docker Compose stack with real model calls. It runs the pull request's code with a real key, so it runs in the `model-evals` environment, where a person approves each run and the key lives. Off until the `MODEL_EVALS` variable is `on`.
- **More required checks.** The main ruleset (`scripts/protect-main.sh`) now requires `agent-approval` and CodeQL's three analyses, beside the browser tests (`e2e`) and the workflow lint (`workflows`, actionlint, zizmor and shellcheck) it already listed. CodeQL now runs on docs-only pull requests too, so a required check is never missing.

## Why

An agent's identity is the first control: with its own, its rights can be smaller than the person's, its work shows in the history, and a rule can treat its pull requests differently. Holding it to a person's approval keeps a human deciding what ships while the agent keeps its speed between gates (AGENTS.md rule 12). Taking away the workflows permission makes the approval rule one the agent can't edit away. Hooks are where the harness itself can stop a mistake before it reaches GitHub, and running the checks before stopping saves a CI round. A model or prompt change is a behaviour change with no compiler to catch it, so it needs evaluations and attacks run on the change itself, not after a deploy.

## Consequences

- **Set up by a person, and off until then.** The App, its key, the `AGENT_APP_SLUG` variable, the review key and the evals environment are created by hand (the runbook). `scripts/protect-main.sh` must be run again for the ruleset and the `model-evals` environment; the agent never runs it (AGENTS.md rule 25). Until then the approval check passes everything, the review and evals don't run, and the hooks still work.
- **The hooks are guardrails, not a boundary.** They stop an honest agent's mistake. A shell command can still write a guarded file in a way the guess doesn't see; the boundary is GitHub's: the App's permissions, the required checks and the person's approval.
- **Authorship can be forged.** The approval check knows the agent by the pull request's author and by commit authors and committers. A commit the agent pushes under someone else's name to their pull request isn't seen as the agent's; the App's own pull requests always are.
- **Model calls cost money.** The review is about A$0.05 a pull request and the evals about A$0.20 a run, each on a key from a workspace with its own spend limit. The evals are advisory until they have a record; the ruleset can require them then, at the cost of every agent change waiting for an approved run.
- **The review is advice.** It can be wrong, and a pull request can try to steer it. `scripts/pr-findings.sh` shows it beside the other findings, to weigh, not to follow.

## Status

Accepted. The hooks run; the App, the review and the evals are built but not set up here, as no key or App exists yet.
