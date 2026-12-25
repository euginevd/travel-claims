# 0105. Payments

**Status:** Accepted, 25 December 2026

Replaces [0004](archive/0004-agent-decides-code-pays.md), [0018](archive/0018-no-gateway-policy-on-payments.md), [0054](archive/0054-audit-fixes.md), [0062](archive/0062-second-audit.md), [0075](archive/0075-approval-limit-a1000-two-people.md) and [0092](archive/0092-australian-dollars.md).

## Context

The claim agent reads text that customers write, so anyone can try to talk it into a payment. Two audits of the app also found limits that weren't enforced in code.

## Risks

Someone talks the agent into a payout, or one person quietly raises what it can pay.

## Decision

The agent records a decision. Code works out the payout, checks the limits and pays, once at most.

- **Limit:** code pays alone up to A$1,000. Anything above waits for a senior handler.
- **Changing it:** a handler proposes and a senior handler approves, never their own proposal. It stays between A$100 and A$5,000.
- **Most it can pay:** never more than was claimed, even when a person overrides the agent.
- **At payment:** code checks the pause switch and the limit again. A sign-off is refused if the amount has changed since the handler saw it.
- **Currency:** people see Australian dollars. Model prices convert at a fixed A$1.50 to US$1.

## Rationale

- A model can be talked into a wrong answer, so payments sit where no prompt reaches.
- Most claims are small and clear-cut, and two people stop one lifting the limit.
- A fixed rate keeps the budget and test scores the same from day to day.

## Alternatives

- **Let the agent call the payment API:** one fooled agent could pay.
- **Guard payments with a Gateway rule:** payments aren't a tool, so there's nothing there to guard.

## Implications

- The worst a fooled agent can do is record a wrong decision.
- Costs are estimates, and the bill will differ a little.
- The fixed rate is in the agent, the Copilot and the api, and a test checks they match.

## Review

Look at this again if the exchange rate moves by more than 10%, or the pilot shows the limit is wrong.

The rules are in [Agents](../spec/agents.md).
