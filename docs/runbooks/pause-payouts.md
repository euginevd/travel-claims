---
type: runbook
owner: Senior handlers
status: active
last-reviewed: 2026-12-20
---

# Pause and resume payouts

## When to use

Money may be going out wrongly: a wrong amount, a payout to the wrong person, or a claim paid that shouldn't be. This stops every payout at once, and the agent keeps deciding.

## Who runs it

A senior handler, from the dashboard. An AI engineer can pause from the AI console. Only a senior handler can resume.

## Steps

1. Dashboard: select **Payouts live** in the header, then **Pause all payouts**. Say why.
2. No senior handler about? AI console: select the payouts pill in the header, say why, and confirm.
3. If the agent is the cause, [switch it off](switch-the-agent-off.md) as well.

## How to confirm it worked

- The header shows payouts as paused, with your name and reason.
- A claim the agent approves now waits for a senior handler, and says payouts are paused.
- A sign-off is refused while payouts are paused.
- AI console, **Govern > Audit log > Switches**: the newest entry is the pause.

## How to undo it

A senior handler resumes, once the cause is fixed:

1. Dashboard: select **Payouts paused**, then **Resume payouts**. Say why.
2. Claims approved during the pause don't pay themselves. On Today, open each one that waits for a sign-off, check the amount and sign it off.

## Who to tell

The head of claims and the AI engineers, at once. If money was paid wrongly, go on to [wrong payout or data exposure](wrong-payout-or-data-exposure.md).
