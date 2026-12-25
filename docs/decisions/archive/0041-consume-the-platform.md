# 0041. The workload consumes the platform; it doesn't build it

**Status:** Superseded by [0117](../0117-landing-zone.md), 25 December 2026. Accepted 12 November 2026.

## Context

Network, keys, WAF and backups are shared by every app in an insurer.

## Decision

It reads `/platform/*` parameters for network, KMS, WAF and zones; Access Analyzer, Transaction Search and backups are the platform's; the account's budget alert is in the bootstrap (AGENTS.md rule 28, decision 54). [The platform spec](../../spec/platform.md) lists what it expects.

## Rationale

Building the platform's pieces blurs who owns them.

Instead of: a `platform` unit.

## Implications

This repo depends on values the platform publishes, listed in [the platform spec](../../spec/platform.md).
