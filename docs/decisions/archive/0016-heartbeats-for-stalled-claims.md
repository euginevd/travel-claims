# 0016. Heartbeats, not a job queue, for stalled claims

**Status:** Superseded by [0107](../0107-claim-agent.md), 25 December 2026. Accepted 10 November 2026.

## Context

A claim can stall when the agent or a model call dies partway.

## Decision

A 20-second heartbeat with a 90-second limit hands a stalled claim back for Retry.

## Rationale

The agent already saves every step, so a stall only needs noticing, and it works on AgentCore Runtime too (#57).

Instead of: SQS visibility timeouts.

## Implications

A stalled claim is noticed within 90 seconds and carries on from its saved steps.
