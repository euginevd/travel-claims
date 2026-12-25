# 0049. The console leads with evals

**Status:** Superseded by [0111](../0111-ai-console.md), 25 December 2026. Accepted 12 November 2026.

## Context

AI engineers open the console to see how good the agent is.

## Decision

It opens on the Scoreboard; the top bar switches between Evals and Security. The improver never sees a held-out score, and engineers run only the practice set by hand.

## Rationale

Evals are the core skill for its audience, and a held-out score fed back wears the exam out. Refines 47.

## Implications

The Overview (decision 58) later became the first page, with evals behind it.
