# 0023. Success criteria in code

**Status:** Superseded by [0109](../0109-evaluation.md), 25 December 2026. Accepted 11 November 2026.

## Context

Someone has to say whether the agent meets its targets.

## Decision

Code works out whether the agent meets its targets, from its scores and payments.

## Rationale

Whether the pilot meets its targets is a fact about scores and payments; a model judging it could be wrong or steered.

Instead of: the Copilot judging it.

## Implications

The console and the quality gate read the same figures, and no prompt can move them.
