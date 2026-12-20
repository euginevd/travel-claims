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

`STAFF_SIGN_IN` picks `cognito`, the default, or `entra`. Entra ID signs staff in through their Cognito pools, so the api checks the same kind of token either way. With it on, the pools take no password of their own. The Entra ID code is for reference and stays off here: the dashboard and the console would still need a redirect to the sign-in page, which isn't built. It supersedes decision 44.

## Status

Accepted. Built as code, switched off
