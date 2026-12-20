# 0015. `MODEL_PROVIDER` switches Claude on AWS; the Anthropic API in `dev` first

- Area: Build
- Date: 2026-11-10

## Context

Bedrock access in the account came later than the first deploy.

## Decision

Only Claude's calls switch; guardrails, AgentCore and the Knowledge Base are AWS either way.

## Why

Anthropic credits and made-up data in `dev`; real data takes Bedrock only.

Instead of: Bedrock only.

## Consequences

`dev` on AWS could call a provider outside Australia, with made-up data only.

## Status

Superseded by [0078](0078-australian-inference-profile.md)
