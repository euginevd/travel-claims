# 0052. Gates by profile, deploy early, one branch per session, short docs

- Area: Way of working
- Date: 2026-11-13

## Context

Early work took many small fixes, and the docs were too long to read.

## Decision

`AGENTS.md` works by gates G0 to G5; cloud work starts with a walking skeleton; who says go to commit, push and merge is decision 56's; docs follow code standard 23's length rule, and this file keeps only decisions in force.

## Why

The first deploy needed 12 fix PRs (#87 to #98), the deploy target changed six times, and long docs were hard to read.

Instead of: the old profile rule's exceptions, a PR per failure, and a full history here.

## Consequences

Work stops at each gate, not at each commit.

## Status

Accepted
