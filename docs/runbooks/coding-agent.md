---
type: runbook
owner: Platform team
status: active
last-reviewed: 2026-12-22
---

# Set up the coding agent's identity, review and model evals

## When to use

Not run on travel-claims itself: the repo is a reference, and these steps are left off on purpose (decision 98, Status). Run them on a repo that adopts the practice.

Once per repo, before the coding agent opens pull requests as itself (decision 98), and again when its App key is rotated or the App must be revoked.

## Who runs it

A repo admin. The agent never runs these steps: they create the identity and the rules it's held to.

## Steps

The App:

1. In GitHub, Settings > Developer settings > GitHub Apps > New GitHub App. Name it (its slug becomes `AGENT_APP_SLUG`). Turn the webhook off. Give it these repository permissions and nothing else: Contents read and write, Pull requests read and write, Metadata read. No Workflows, Administration, Actions, Secrets or Environments.
2. Make it installable only on this account, create it, and note its Client ID.
3. Generate a private key and save it outside the repo, for example `~/.config/undercover-agent/app.pem`, readable by the agent's environment only.
4. Install the App on this repository only.
5. Add the repo variable `AGENT_APP_SLUG` (Settings > Secrets and variables > Actions > Variables).
6. Run the agent where your own GitHub login isn't: a devcontainer or a separate OS user, with no `gh auth login` and no git credentials of yours. Otherwise it can act as you and every rule below is advice (decision 98, Consequences). There, set `AGENT_APP_CLIENT_ID`, `AGENT_APP_SLUG` and `AGENT_APP_KEY` (the key's path). The agent then pushes and opens pull requests with `bash scripts/agent-as.sh git push ...` and `bash scripts/agent-as.sh gh pr create ...`, and brings its branch up to date with `bash scripts/agent-as.sh gh pr update-branch`, not a local rebase. Each new push needs your approval again.

The rules:

7. Run `bash scripts/protect-main.sh` (or with `production`). It requires `agent-approval` and, on a public repo, the CodeQL checks, each only from GitHub Actions, and creates the `model-evals` environment with you as its reviewer.

The advisory review (optional):

8. In the Anthropic Console, make a workspace for CI with a monthly spend limit and a key in it. Add the key as the repo secret `ANTHROPIC_REVIEW_KEY`.

The model evals (optional):

9. In the same workspace, make a second key. Add it to the `model-evals` environment as the secret `ANTHROPIC_API_KEY`, and the workspace's ID as the environment variable `ANTHROPIC_WORKSPACE_ID`.
10. Set the repo variable `MODEL_EVALS` to `on`.

To revoke the agent: suspend or uninstall the App (Settings > Applications), or delete its key. Its tokens stop within an hour.

## How to confirm it worked

- A pull request opened with `scripts/agent-as.sh` shows the App as its author, and its `agent-approval` check fails until you approve its latest commit, then passes.
- A push from the App that changes a file in `.github/workflows/` is refused by GitHub.
- A pull request gets one comment starting "Advisory review".
- A pull request that changes `apps/agent/src/` waits for your approval in `model-evals`, then runs the evaluation and the six red-team attacks.

## How to undo it

Uninstall the App and delete the `AGENT_APP_SLUG` variable: the approval check then passes everything. Delete `ANTHROPIC_REVIEW_KEY` to stop the review and set `MODEL_EVALS` to anything but `on` to stop the evals.

## Who to tell

The security team, if the App's key may have leaked: revoke the key first, then rotate.
