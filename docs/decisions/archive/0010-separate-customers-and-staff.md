# 0010. Separate apps and identities for customers and staff

**Status:** Superseded by [0113](../0113-sign-in.md), 25 December 2026. Accepted 8 November 2026.

## Context

Customers and handlers use the same claims, with very different rights.

## Decision

Customers and staff get their own apps, each with its own token issuer and audience.

## Rationale

A customer token fails the staff API's signature and audience checks before any role check, so one bug can't expose the queue or payments.

Instead of: one app with a role claim.

## Implications

Two apps and two token issuers to run, and no shared sign-in between them.
