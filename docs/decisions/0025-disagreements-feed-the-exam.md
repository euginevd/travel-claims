# 0025. Live disagreements feed the evaluation set, never the held-out set

- Area: Delivery
- Date: 2026-11-11

## Context

Handlers overrule the agent on live claims, and those cases are worth testing against.

## Decision

An engineer adds each by hand; flagged claims are refused (R29).

## Why

An override is the best new test, and the held-out set must stay unseen.

Instead of: adding them automatically.

## Consequences

The evaluation set grows with real cases; the held-out set stays a fair test.

## Status

Accepted
