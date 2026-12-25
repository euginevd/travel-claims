# 0042. Review fixes before the first deploy

**Status:** Withdrawn 25 December 2026: the fixes are in, and the accepted risk is in the security page. Accepted 12 November 2026.

## Context

A review of the branch came before the first deploy.

## Decision

Machine-client secrets in Terraform state accepted as trade-off 14; tokens reused until five minutes before expiry; a failed vault call at start is logged, not fatal; api timeout 60 seconds; each app fetches only its own credentials; teardown deletes only this project's buckets.

## Rationale

The branch review found them.

Instead of: deploying first.

## Implications

The known weak spot, client secrets in state, is written down as trade-off 14.
