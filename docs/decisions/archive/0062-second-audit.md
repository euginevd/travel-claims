# 0062. Second audit: the limits the first one missed, in code

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 13 November 2026.

## Context

A second audit looked for limits the first one missed.

## Decision

A payout is never worked out to more than the amount claimed; a file added after the hidden-instruction check is checked before a specialist reads it; a sign-off carries the amount the handler saw and is refused if it changed; the api checks a red-team report against its own payments and attack list before it can keep a candidate (one result an attack, none left out; a report naming another unpaid claim still passes, [#180](https://github.com/euginevd/travel-claims/issues/180)); customer memory keeps section numbers and check counts, never text the model wrote; the Copilot starts at most three claims a turn and checks a note against the whole conversation; the agents' and Copilot's roles call Claude only through Australian profiles and regions; the pipeline fails rather than passes when a plan, repository or bucket can't be read, and the teardown deletes nothing when it can't read the bootstrap.

## Rationale

An audit of the whole repo and of #117 found each one; what's left is in the repo's issues.

Instead of: trusting the model's lines, the caller's report and a green run.

## Implications

Each limit is in code with a test.
