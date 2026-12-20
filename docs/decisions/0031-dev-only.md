# 0031. One environment, `dev`

- Area: Platform
- Date: 2026-11-11

## Context

With no customers there was nothing to run in production.

## Decision

No `prod` target, parameter, branch or setting anywhere, and `dev` tears down cleanly.

## Why

A real service would be a new decision (28).

Instead of: `prod` wired in, unused.

## Consequences

The whole design was shown in one account.

## Status

Superseded by [0079](0079-environments-from-the-landing-zone.md)
