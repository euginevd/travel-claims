# 0038. The enterprise gaps closed, each where it belongs

- Area: Platform
- Date: 2026-11-12

## Context

A review against what an insurer expects found gaps.

## Decision

DSQL through PrivateLink when private; guardrails on output (grounding, and card, bank, tax and passport numbers); the agent calls the api with a machine token; ADOT traces; AgentCore Evaluations samples `EVALUATION_SAMPLING`%; `Backup=daily` tags.

## Why

Controls an insurer expects, each with its owner.

Instead of: listing them as gaps.

## Consequences

Each control has an owner: the app, or the platform.

## Status

Accepted
