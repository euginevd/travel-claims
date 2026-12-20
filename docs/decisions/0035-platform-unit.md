# 0035. Account-wide settings in their own unit

- Area: Platform
- Date: 2026-11-12

## Context

Some settings are one per account, not one per app.

## Decision

Keep the account-wide settings in a `platform` unit that can be skipped.

## Why

A platform team already runs these for every workload.

## Consequences

None now: the platform's pieces left this repo.

## Status

Superseded by [0041](0041-consume-the-platform.md)
