# 0083. Rollout stage

**Status:** Superseded by [0119](../0119-settings-and-rollout.md), 25 December 2026. Accepted as design 20 December 2026. The flag isn't built: the agent switch and the approval limit are the controls today

## Context

An insurer won't let an agent pay on its first day.

## Decision

A rollout stage sets what the agent may do in prod: shadow (decides, pays nothing), assisted (a handler confirms every payout) or autonomous (pays alone under the limit).

## Rationale

Trust is earned in steps, each one on evidence.

## Implications

Each stage has a gate in [the intent](../../intent.md), signed off by the head of claims.
