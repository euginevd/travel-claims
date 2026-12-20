# 0088. MFA for every customer

- Area: Build
- Date: 2026-12-20

## Context

A customer's account holds their claims and receipts.

## Decision

The customer pool requires MFA from the first sign-in, with codes from an authenticator app.

## Why

A stolen password alone then opens nothing, and an app's codes can't be intercepted the way texts can.

## Consequences

Every customer sets up an authenticator when they sign up. The shared test customer can't sign in to a pool that requires it.

## Status

Accepted. Not built yet: [#174](https://github.com/euginevd/travel-claims/issues/174)
