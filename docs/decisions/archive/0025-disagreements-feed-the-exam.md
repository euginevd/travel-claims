# 0025. Live disagreements feed the evaluation set, never the held-out set

**Status:** Superseded by [0109](../0109-evaluation.md), 25 December 2026. Accepted 11 November 2026.

## Context

Handlers overrule the agent on live claims, and those cases are worth testing against.

## Decision

An engineer adds each by hand; flagged claims are refused (R29).

## Rationale

An override is the best new test, and the held-out set must stay unseen.

Instead of: adding them automatically.

## Implications

The evaluation set grows with real cases; the held-out set stays a fair test.
