# 0004. The agent decides; code pays

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 8 November 2026.

## Context

The claim agent reads text customers write, so anyone can try to talk it into a payment.

## Decision

The agent records a decision. Deterministic code works out the payout, checks the limits and pays, once at most.

## Rationale

A model can be talked into a wrong answer, so limits and payments sit where no prompt reaches (spec 20).

Instead of: the agent calling the payment API.

## Implications

The worst a fooled agent can do is record a wrong decision. The limit, the pause switch and the guardian still stand before any money moves.
