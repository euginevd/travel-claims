# 0028. Work to the prototype profile

**Status:** Superseded by [0122](../0122-way-of-working.md), 25 December 2026. Accepted 11 November 2026.

## Context

AGENTS.md has two ways of working, for a prototype and for production.

## Decision

Eugine owns the code and accepts every trade-off in [the security spec](../../spec/security.md#9-trade-offs); the threat model, 80% coverage and the scans stay.

## Rationale

A demonstration on made-up data, where speed matters more than gates. To become `production`: a new decision, the threat model and costs re-approved, abuse-case tests, a fix or named acceptor per trade-off, a second reviewer on `main` and the apply environments, and data in Australia.

## Implications

Changes merge on green checks without a second person. Moving to `production` means the steps listed above.
