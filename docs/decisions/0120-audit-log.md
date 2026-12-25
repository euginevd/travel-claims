# 0120. Audit log

**Status:** Accepted, 25 December 2026

Replaces [0060](archive/0060-audit-log-hash-chain.md), [0089](archive/0089-audit-seals-written-once.md), [0093](archive/0093-agent-actions-in-audit-log.md) and [0102](archive/0102-alerts-reuse-the-chain-check.md).

## Context

The audit log sits in a database that someone could edit. It used to hold only what people did, not what the agent decided and paid.

## Risks

Someone changes the record of a payment and nobody can tell.

## Decision

Every entry is sealed with a digest and linked to the one before.

- **What's in it:** each decision and payment the agent makes on a live claim, and every override, switch and setting a person changes.
- **Copies:** on AWS, each seal is copied once to storage that refuses an overwrite.
- **Checks:** every check compares all seals with their copies and names any record changed or removed.
- **Alerts:** they reuse the last check for up to five minutes. The Audit page always checks afresh.

## Rationale

- The agent moves money, so its actions need the strongest record.
- A copy that can be replaced proves nothing.
- Checking the whole log for every open page would cost more as it grows.

## Implications

- An entry changed before its first seal isn't caught. That gap can be five minutes, or longer if nobody has the console open.
- Someone holding both the deploy role and the database could still forge the log.
- A database rebuilt from empty needs an empty audit store too.
- Resetting the demo doesn't clear the log.

## Review

Look at this again before production, when nobody should be able to delete a copy.

The controls are in [Security](../spec/security.md).
