# 0035. Account-wide settings in their own unit

**Status:** Superseded by [0041](../0041-consume-the-platform.md). Decided 12 November 2026

## Context

Some settings are one per account, not one per app.

## Decision

Keep the account-wide settings in a `platform` unit that can be skipped.

## Rationale

A platform team already runs these for every workload.

## Implications

None now: the platform's pieces left this repo.
