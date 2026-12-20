# 0081. Staff sign in with Entra ID

- Area: Delivery
- Date: 2026-12-20

## Context

Decision 44 planned for Okta. The landing zone uses Microsoft Entra ID.

## Decision

Handlers and engineers sign in through the landing zone's Entra ID, with MFA enforced by Conditional Access. Cognito stays in the sandbox. A flag picks the issuer.

## Why

Insurers join business apps to their corporate sign-in, and Conditional Access keeps MFA out of the app's code.

## Consequences

The Entra ID code is for reference and stays off here. It supersedes decision 44.

## Status

Accepted. Not built yet: [#176](https://github.com/euginevd/travel-claims/issues/176)
