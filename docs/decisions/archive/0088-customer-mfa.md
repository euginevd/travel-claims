# 0088. MFA for every customer

**Status:** Superseded by [0113](../0113-sign-in.md), 25 December 2026. Accepted 20 December 2026. Built as code; nothing is deployed

## Context

A customer's account holds their claims and receipts.

## Decision

The customer pool requires MFA from the first sign-in, with codes from an authenticator app.

## Rationale

A stolen password alone then opens nothing, and an app's codes can't be intercepted the way texts can.

## Implications

Every customer sets up an authenticator at their first sign-in, with a setup key the portal shows. The shared test customer and the red team's attacker can't sign in to a pool that requires it, so on AWS the portal's demo button stops working, and so does the whole red team, which signs its attacker in before any attack. Locally nothing changes, as the local sign-in has no MFA.
