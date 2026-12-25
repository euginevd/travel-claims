# 0089. Audit seals are written once, and every one is checked

**Status:** Superseded by [0120](../0120-audit-log.md), 25 December 2026. Accepted 20 December 2026.

## Context

Decision 60 copied each seal to S3 and compared only the newest. A rewritten chain could overwrite its copies, and a second override replaced the first one's record.

## Decision

Each seal's copy is written once, under its own name, after it's committed, and the bucket refuses an overwrite, and a delete by anyone but the deploy role. Every check compares every seal with its copy. Each override of a claim is kept as its own entry.

## Rationale

A copy that can be replaced proves nothing.

## Implications

A demo reset no longer clears the audit log. A seal past the end of the chain, or one that doesn't match its copy, is named at the next check. A database rebuilt from empty needs an empty audit bucket too, since the old copies can't be replaced. The deploy role can still delete copies, so a teardown works: someone holding both it and the database could forge the chain. It refines decision 60.
