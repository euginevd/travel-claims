---
type: runbook
owner: AI engineers
status: active
last-reviewed: 2026-12-22
---

# Replay claims after an outage

## When to use

The agent, the model or AgentCore was down, and claims are waiting or stopped partway. Nothing needs to be sent in again: every claim is in the database, and the agent saves each step.

## Who runs it

An AI engineer checks that the service is back. A senior handler turns the agent on.

## Steps

1. Check that the cause is over. On AWS: the alarms are clear and Bedrock answers. Locally: `docker compose ps` shows every service healthy.
2. Dashboard, Today: note the claims waiting for the agent and the ones that stopped partway.
3. Dashboard: if the agent is off, [turn it on](switch-the-agent-off.md#how-to-undo-it). It works the waiting claims, a few at once.
4. A claim that stopped partway has had no heartbeat for 90 seconds. The agent picks it up by itself, twice at most, from its last saved step.
5. If one is still stopped after that, open it on the dashboard and select **Retry**. If it stops again, tell the AI engineers, and if the claim can't wait, a handler decides it by hand from the same page: **Approve** or **Decline**, with a reason and a note, within the handler's approval limit ([switch the agent off](switch-the-agent-off.md#steps), step 5). The agent's work on it then stops: it can't record a decision or pay a claim a handler decided.
6. AI console: stop any exam run that stalled, and start it again.

## How to confirm it worked

- Today shows no claim stopped and the number waiting falls.
- Each replayed claim has one decision and, at most, one payment. The api refuses a second payment for a claim, and the agent can't start or decide a claim a handler decided by hand during the outage.
- The audit log's chain is intact.

## How to undo it

Not applicable: a replay adds steps to a claim and never repeats a payment. To stop it, [switch the agent off](switch-the-agent-off.md).

## Who to tell

The senior handlers, with how many claims are waiting. The head of claims, if any customer has waited longer than the Code of Practice allows.
