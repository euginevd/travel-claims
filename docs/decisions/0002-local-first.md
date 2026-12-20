# 0002. Local first, then AWS

- Area: Delivery
- Date: 2026-11-08

## Context

Every deployed hour on AWS costs money, and most faults show up on a laptop.

## Decision

Build and prove the app locally with Docker, then deploy it to AWS.

## Why

Prove the app on a laptop before it costs AWS money (spec 4–5).

Instead of: building straight onto AWS.

## Consequences

Docker Compose runs every app. Nothing is deployed until it works there.

## Status

Accepted
