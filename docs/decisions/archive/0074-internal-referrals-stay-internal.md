# 0074. A referral that's internal never drafts a request to the customer

**Status:** Superseded by [0106](../0106-human-decision.md), 25 December 2026. Accepted 18 November 2026.

## Context

Some referrals are about fraud, and the drafting assistant writes to customers.

## Decision

When the check that failed is about investigations, repeat claims, duplicates, fraud or hidden instructions, the dashboard says there's nothing to ask and the handler decides.

## Rationale

The draft copied the check's note word for word, so Oliver would have read "Refer to SIU before payment"; telling a customer about a fraud referral tips them off, and telling an attacker what was caught helps the next attempt.

## Implications

The handler decides these with no draft letter.
