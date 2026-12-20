# 0023. Success criteria in code

- Area: Delivery
- Date: 2026-11-11

## Context

Someone has to say whether the agent meets its targets.

## Decision

Code works out whether the agent meets its targets, from its scores and payments.

## Why

Whether the pilot meets its targets is a fact about scores and payments; a model judging it could be wrong or steered.

Instead of: the Copilot judging it.

## Consequences

The console and the quality gate read the same figures, and no prompt can move them.

## Status

Accepted
