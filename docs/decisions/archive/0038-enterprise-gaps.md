# 0038. The enterprise gaps closed, each where it belongs

**Status:** Superseded by [0119](../0119-settings-and-rollout.md), 25 December 2026. Accepted 12 November 2026.

## Context

A review against what an insurer expects found gaps.

## Decision

DSQL through PrivateLink when private; guardrails on output (grounding, and card, bank, tax and passport numbers); the agent calls the api with a machine token; ADOT traces; AgentCore Evaluations samples `EVALUATION_SAMPLING`%; `Backup=daily` tags.

## Rationale

Controls an insurer expects, each with its owner.

Instead of: listing them as gaps.

## Implications

Each control has an owner: the app, or the platform.
