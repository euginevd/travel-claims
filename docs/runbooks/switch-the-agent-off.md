---
type: runbook
owner: Senior handlers
status: active
last-reviewed: 2026-12-20
---

# Switch the agent off, and back on

## When to use

The agent is deciding claims wrongly, an attack may have got through, or the model is down. Switching it off stops the agent taking claims. The ones it hasn't worked wait.

## Who runs it

A senior handler, from the dashboard. An AI engineer can switch it off from the AI console, and can't switch it on.

## Steps

1. Dashboard: select **Agent on** in the header, then **Turn the agent off**. Say why.
2. No senior handler about? AI console: select the agent's green pill in the header, say why, then **Turn the agent off**.
3. Claims the agent has already started will finish. If money is the worry, [pause payouts](pause-payouts.md) too.
4. Handlers carry on with the claims the agent already referred. A claim it hasn't worked can't be decided by hand yet ([#197](https://github.com/euginevd/travel-claims/issues/197)), so it waits for the agent to come back. Don't press **Work this claim**: it starts the agent on that one claim, even with the switch off.

## How to confirm it worked

- The header shows the agent as off, with your name and reason.
- Today shows no claim in progress once the last one finishes.
- AI console, **Govern > Audit log > Switches**: the newest entry is the switch, with who and why.

## How to undo it

A senior handler turns it back on, once the cause is fixed:

1. Check that the AI console's Overview shows the release gates met.
2. Dashboard: select **Agent off**, then **Turn the agent on**. It starts on the waiting claims, a few at once.
3. If the daily budget switched it off, it can't go back on until the next day (UTC), or until the budget has room (AI console, **Govern > Cost**). Until then Work this claim, retries, dispatches, the red team, evaluations and the assistants are refused too.

## Who to tell

The AI engineers, at once. The head of claims, if the agent will be off for more than an hour: new claims wait until it's back.
