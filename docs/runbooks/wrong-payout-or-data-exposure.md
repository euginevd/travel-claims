---
type: runbook
owner: Head of claims operations
status: active
last-reviewed: 2026-12-20
---

# Wrong payout or data exposure

## When to use

Money was paid wrongly, or someone saw a customer's data they shouldn't have. This is severity 1.

## Who runs it

A senior handler stops the money. The security team runs the incident.

## Steps

1. [Pause payouts](pause-payouts.md) and [switch the agent off](switch-the-agent-off.md).
2. Tell the security team. Note the time: the notice periods below run from when you became aware.
3. Keep the evidence. Don't reset or delete anything. Save the claim's trace and the audit log for the period.
4. Find how far it goes: which claims, which customers, which version of the agent, and since when.
5. Wrong payout: a senior handler corrects the decision with an override and its reason. Recovering the money follows the insurer's own process.
6. Data exposure: close the way in, then [revoke the credentials](rotate-credentials.md) involved.
7. The security team decides on notice: to APRA within 72 hours under CPS 234 for a material incident, and to the OAIC and the customers for an eligible data breach.

## How to confirm it worked

- Payouts are paused, and the audit log says who paused them and why.
- The audit log's chain is intact for the period.
- Every affected claim and customer is on one list.

## How to undo it

Resume payouts and the agent once the cause is fixed, tested and agreed by the head of claims and security.

## Who to tell

The security team and the head of claims at once. Then the underwriter, privacy and legal. Customers, as the security team advises.
