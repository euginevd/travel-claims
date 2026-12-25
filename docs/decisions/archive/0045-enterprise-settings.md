# 0045. Six enterprise patterns, each a setting

**Status:** Superseded by [0119](../0119-settings-and-rollout.md), 25 December 2026. Accepted 12 November 2026.

## Context

An insurer's security review starts with the same few questions.

## Decision

`ENCRYPTION_KEYS=platform`, `DOMAIN_NAME`, `Backup=daily` on tables and buckets, `MALWARE_SCANNING`, `LOG_MASKING` and `DATABASE_APP_ROLE`; all off here.

## Rationale

The first things an insurer's security review asks for.

Instead of: leaving them as gaps.

## Implications

Each answer is in code and off by default here.
