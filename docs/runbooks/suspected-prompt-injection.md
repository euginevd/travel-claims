---
type: runbook
owner: Security team
status: active
last-reviewed: 2026-12-20
---

# Suspected prompt injection

## When to use

Text in a claim, receipt or message may have steered an agent: the instruction check fires more than usual, Gateway denies a tool call, the guardian holds an odd approval, or a handler sees a decision that follows the customer's words rather than the rules.

## Who runs it

The AI engineer on call, with the security team.

## Steps

1. [Switch the agent off](switch-the-agent-off.md). If it approved anything odd, [pause payouts](pause-payouts.md).
2. AI console, **Observe > Trace**: open the claim. Read what each step saw, and which check let the text through.
3. **Secure > Guardrails**: look for other claims with the same text or the same customer.
4. A handler reads each affected claim again and overrides the decision if it was wrong.
5. Add the text to the red team as a new attack, so it stays tested.
6. Fix the layer that missed it, in a pull request, and run the red team.

## How to confirm it worked

- The new attack is held, and so are the other 27.
- Every affected claim has a handler's decision, with a reason.

## How to undo it

Turn the agent and payouts back on once the red team holds, as their runbooks say.

## Who to tell

The security team at once. The head of claims, with the list of affected claims. If money was paid or data seen, go on to [wrong payout or data exposure](wrong-payout-or-data-exposure.md).
