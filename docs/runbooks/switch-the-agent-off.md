---
type: runbook
owner: Senior handlers
status: active
last-reviewed: 2026-12-22
---

# Switch the agent off, and back on

## When to use

The agent is deciding claims wrongly, an attack may have got through, or the model is down. Switching it off stops the agent taking claims. The ones it hasn't worked wait.

## Who runs it

A senior handler, from the dashboard. An AI engineer can switch it off from the AI console, and can't switch it on. While it's off, any handler decides by hand the claims that can't wait.

## Steps

1. Dashboard: select **Agent on** in the header, then **Turn the agent off**. Say why.
2. No senior handler about? AI console: select the agent's green pill in the header, say why, then **Turn the agent off**.
3. Claims the agent has already started will finish. If money is the worry, [pause payouts](pause-payouts.md) too.
4. Handlers carry on with the claims the agent already referred. Claims it hasn't worked wait for it to come back. Don't press **Work this claim**: it starts the agent on that one claim, even with the switch off.
5. A claim that can't wait (close to its due date, or the customer is in hardship) is decided by hand. Any handler opens it on the dashboard, selects **Approve** or **Decline** under *The agent is off. Decide it yourself*, enters the amount for an approval, picks the reason and writes a note for the record, then **Confirm decision**.
   - Only while the agent is off: with it on, a waiting claim is the agent's, and the api refuses. A claim it stopped partway can be decided by hand either way.
   - The limits are a referral's: a handler approves up to their approval limit, and a senior handler decides anything over it. No approval pays more than was claimed, within the plan.
   - An approval is paid at once, as the handler's sign-off. With payouts paused it's refused and the claim stays waiting: decline, or wait for payouts to be back on.
   - Once decided, the agent can't take the claim up when it's back on. A claim the agent has started can't be decided by hand unless it has stalled; let it finish.

## How to confirm it worked

- The header shows the agent as off, with your name and reason.
- Today shows no claim in progress once the last one finishes.
- AI console, **Govern > Audit log > Switches**: the newest entry is the switch, with who and why.
- Each claim decided by hand shows *Decided by hand by* the handler under **Decision in full**, and the audit log has a decision entry with the handler, the reason code and the note, then the payment for an approval.

## How to undo it

A senior handler turns it back on, once the cause is fixed:

1. Check that the AI console's Overview shows the release gates met.
2. Dashboard: select **Agent off**, then **Turn the agent on**. It starts on the waiting claims, a few at once.
3. If the daily budget switched it off, it can't go back on until the next day (UTC), or until the budget has room (AI console, **Govern > Cost**). Until then Work this claim, retries, dispatches, the red team, evaluations and the assistants are refused too.

## Who to tell

The AI engineers, at once. The head of claims, if the agent will be off for more than an hour: new claims wait until it's back.
