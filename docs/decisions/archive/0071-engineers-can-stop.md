# 0071. Engineers can stop the agent and payouts from the console, never start them

**Status:** Superseded by [0111](../0111-ai-console.md), 25 December 2026. Accepted 18 November 2026.

## Context

The people watching the agents are often the first to see something wrong.

## Decision

The header's green pills open a card asking why; `POST /api/engineering/switches/agent/off` and `/payouts/pause` record the engineer's name and id in the audit history like a senior's change, with no sign-off rights. There is no route to turn either back on.

## Rationale

The people watching the agents (Live, Posture, alerts) are often first to see something wrong, and a stop that waits for a senior handler is slower than it should be; a stop is safe, a restart is a business decision.

Instead of: engineers with both directions (an engineer could resume payouts, which the threat model gives to senior handlers), or read-only pills.

## Implications

Stopping is quick. Starting again waits for a senior handler.
