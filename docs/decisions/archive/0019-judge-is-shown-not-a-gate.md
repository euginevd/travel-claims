# 0019. The judge runs in the agent service and is shown, never a gate

**Status:** Superseded by [0109](../0109-evaluation.md), 25 December 2026. Accepted 10 November 2026.

## Context

A second model can grade how well the claim agent explains itself.

## Decision

The judge runs inside the agent service. Its grades are shown to engineers and decide nothing.

## Rationale

Every model call goes through the agent's one model module, and a grade can be swayed, so it informs but never keeps a version or pays (spec 24, R26).

Instead of: the judge in the api, or in the keep-or-roll-back rule.

## Implications

Engineers see the grades. No grade changes a claim, a version or a payment.
