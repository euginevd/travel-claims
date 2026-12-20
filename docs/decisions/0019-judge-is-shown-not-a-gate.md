# 0019. The judge runs in the agent service and is shown, never a gate

- Area: Agents
- Date: 2026-11-10

## Context

A second model can grade how well the claim agent explains itself.

## Decision

The judge runs inside the agent service. Its grades are shown to engineers and decide nothing.

## Why

Every model call goes through the agent's one model module, and a grade can be swayed, so it informs but never keeps a version or pays (spec 24, R26).

Instead of: the judge in the api, or in the keep-or-roll-back rule.

## Consequences

Engineers see the grades. No grade changes a claim, a version or a payment.

## Status

Accepted
