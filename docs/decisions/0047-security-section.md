# 0047. A Security section in the console

- Area: Experience
- Date: 2026-11-12

## Context

The red team's results had no home that said what they meant.

## Decision

Posture answers "would we stop an attack?" from the latest red-team run against the version in use, the threat catalogue and controls that fired; each red-team run keeps the agent version it attacked.

## Why

Figures worked out in code cost nothing and can't be steered. Decision 49 sets the console's order.

## Consequences

Posture reads the red team, the threat catalogue and the controls that fired.

## Status

Accepted
