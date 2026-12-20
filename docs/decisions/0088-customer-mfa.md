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

Every customer sets up an authenticator at their first sign-in, with a setup key the portal shows. The shared test customer and the red team's attacker can't sign in to a pool that requires it, so on AWS the portal's demo button stops working, and so does the whole red team, which signs its attacker in before any attack. Locally nothing changes, as the local sign-in has no MFA.

## Status

Accepted. Built as code; nothing is deployed
