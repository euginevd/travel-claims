# 0002. Local first, then AWS

**Status:** Superseded by [0116](../0116-hosting.md), 25 December 2026. Accepted 8 November 2026.

## Context

Every deployed hour on AWS costs money, and most faults show up on a laptop.

## Decision

Build and prove the app locally with Docker, then deploy it to AWS.

## Rationale

Prove the app on a laptop before it costs AWS money (spec 4–5).

Instead of: building straight onto AWS.

## Implications

Docker Compose runs every app. Nothing is deployed until it works there.
