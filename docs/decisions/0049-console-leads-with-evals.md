# 0049. The console leads with evals

- Area: Experience
- Date: 2026-11-12

## Context

AI engineers open the console to see how good the agent is.

## Decision

It opens on the Scoreboard; the top bar switches between Evals and Security. The improver never sees a held-out score, and engineers run only the practice set by hand.

## Why

Evals are the core skill for its audience, and a held-out score fed back wears the exam out. Refines 47.

## Consequences

The Overview (decision 58) later became the first page, with evals behind it.

## Status

Accepted
