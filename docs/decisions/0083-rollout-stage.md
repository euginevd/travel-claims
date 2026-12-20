# 0083. Rollout stage

- Area: Flags
- Date: 2026-12-20

## Context

An insurer won't let an agent pay on its first day.

## Decision

A rollout stage sets what the agent may do in prod: shadow (decides, pays nothing), assisted (a handler confirms every payout) or autonomous (pays alone under the limit).

## Why

Trust is earned in steps, each one on evidence.

## Consequences

Each stage has a gate in [the intent](../intent.md), signed off by the head of claims.

## Status

Accepted as design. The flag isn't built: the agent switch and the approval limit are the controls today
