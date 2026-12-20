# 0041. The workload consumes the platform; it doesn't build it

- Area: Platform
- Date: 2026-11-12

## Context

Network, keys, WAF and backups are shared by every app in an insurer.

## Decision

It reads `/platform/*` parameters for network, KMS, WAF and zones; Access Analyzer, Transaction Search and backups are the platform's; the account's budget alert is in the bootstrap (AGENTS.md rule 28, decision 54). [The platform spec](../spec/platform.md) lists what it expects.

## Why

Building the platform's pieces blurs who owns them.

Instead of: a `platform` unit.

## Consequences

This repo depends on values the platform publishes, listed in [the platform spec](../spec/platform.md).

## Status

Accepted
