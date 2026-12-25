# 0094. A second reviewer is designed, not required here

**Status:** Superseded by [0121](../0121-release-pipeline.md), 25 December 2026. Accepted 20 December 2026.

## Context

In production, nobody should merge or deploy to prod alone. This repo is a reference architecture with one owner, and nothing is deployed.

## Decision

The design includes a second reviewer: one approval from someone else on every pull request to `main`, and on every prod deploy. `REVIEWER=<login> bash scripts/protect-main.sh production` sets both. This repo leaves them off.

## Rationale

With one owner, requiring a second person would stop every merge and protect nothing. A team that copies this design runs one command.

## Implications

Here, one person can still merge, which is an accepted risk ([security.md](../../spec/security.md), trade-offs 1 and 12). The script refuses to run without a second person who has write access.
