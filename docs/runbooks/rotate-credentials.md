---
type: runbook
owner: Platform team
status: active
last-reviewed: 2026-12-20
---

# Rotate or revoke an agent's credentials

## When to use

A key or client secret may have leaked, an agent's identity may be misused, or a regular rotation is due.

## Who runs it

An AI engineer opens the pull request. The platform team approves it. In an incident, the security team can revoke first and review after.

## Steps

No app holds a long-lived shared secret. Each has a workload identity, and its client secret sits in AgentCore Identity's token vault.

On AWS:

1. In an incident, [switch the agent off](switch-the-agent-off.md) first.
2. To revoke one app now, disable its client in the services user pool (Amazon Cognito console). Its tokens stop within an hour.
3. To rotate, replace the app's client in the `identity` unit (`infra/aws/identity/`) in a pull request. Applying it makes a new secret and puts it in the vault.
4. Apply `functions` and `agent` after it, so each app picks up the new secret.

Locally:

1. Put a new `UNDERCOVER_API_KEY` in `.env`, then run `docker compose up -d`.
2. For the model key, revoke it in the Anthropic Console, put the new one in `.env` and restart the same way.

## How to confirm it worked

- The agent works a claim from start to finish.
- A call with the old secret is refused with a 401.
- No secret appears in the pull request, the logs or the plan.

## How to undo it

A revoked client can't be brought back. Rotate again if the new one doesn't work.

## Who to tell

The security team, if it was a leak. The AI engineers, before a planned rotation.
