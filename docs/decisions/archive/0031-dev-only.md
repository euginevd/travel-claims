# 0031. One environment, `dev`

**Status:** Superseded by [0079](../0079-environments-from-the-landing-zone.md). Decided 11 November 2026

## Context

With no customers there was nothing to run in production.

## Decision

No `prod` target, parameter, branch or setting anywhere, and `dev` tears down cleanly.

## Rationale

A real service would be a new decision (28).

Instead of: `prod` wired in, unused.

## Implications

The whole design was shown in one account.
