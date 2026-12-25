# 0086. Threat model first

**Status:** Accepted, 20 December 2026

## Context

Controls added after the code cost more and miss more.

## Decision

Write the STRIDE threat model and the OWASP ASVS baseline before any code, and review them on any new tool, agent or data flow.

## Rationale

Security is designed in, not bolted on.

## Implications

[The threat model](../threat-model.md) changes in the same pull request as the thing it covers.
