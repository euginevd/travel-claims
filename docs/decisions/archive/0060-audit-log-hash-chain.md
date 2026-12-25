# 0060. The audit log is a hash chain

**Status:** Superseded by [0120](../0120-audit-log.md), 25 December 2026. Accepted 13 November 2026.

## Context

The audit log sits in a database that someone can edit.

## Decision

Each entry is sealed once with a SHA-256 digest of what it says, chained to the seal before, in an append-only table; every read of the log or the alerts checks the chain and names any record changed or removed after sealing.

## Rationale

An audit log anyone with the database can quietly edit proves little. Limits: an entry changed before its first seal isn't caught, and a role that can rewrite the seals could hide a change; on AWS each seal is also copied to an S3 bucket with Object Lock (governance mode, a day's retention, so a prototype teardown still works; production would use compliance mode), and the check compares the newest seal with its copy.

## Implications

Any change after sealing is named on the next read. Decision 89 closes the limit on the copies.
