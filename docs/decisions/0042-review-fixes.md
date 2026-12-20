# 0042. Review fixes before the first deploy

- Area: Delivery
- Date: 2026-11-12

## Context

A review of the branch came before the first deploy.

## Decision

Machine-client secrets in Terraform state accepted as trade-off 14; tokens reused until five minutes before expiry; a failed vault call at start is logged, not fatal; api timeout 60 seconds; each app fetches only its own credentials; teardown deletes only this project's buckets.

## Why

The branch review found them.

Instead of: deploying first.

## Consequences

The known weak spot, client secrets in state, is written down as trade-off 14.

## Status

Accepted
