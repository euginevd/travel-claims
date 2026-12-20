# 0086. Threat model first

- Area: Way of working
- Date: 2026-12-20

## Context

Controls added after the code cost more and miss more.

## Decision

Write the STRIDE threat model and the OWASP ASVS baseline before any code, and review them on any new tool, agent or data flow.

## Why

Security is designed in, not bolted on.

## Consequences

[The threat model](../threat-model.md) changes in the same pull request as the thing it covers.

## Status

Accepted
