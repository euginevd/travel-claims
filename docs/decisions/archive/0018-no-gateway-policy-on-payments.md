# 0018. No Gateway policy on payments

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 10 November 2026.

## Context

Gateway can apply tool rules, and payments look like the obvious thing to guard there.

## Decision

Payments aren't a tool, so Gateway has no policy for them.

## Rationale

The model can't reach a payment; code pays after the api checks the limit and kill switch (decision 4, R2, R21).

Instead of: adding one anyway.

## Implications

Payment rules live in one place, the api, with their own tests.
