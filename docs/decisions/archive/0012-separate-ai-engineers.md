# 0012. A separate console and identity for AI engineers

**Status:** Superseded by [0113](../0113-sign-in.md), 25 December 2026. Accepted 9 November 2026.

## Context

The people who change the agent aren't the people who work claims.

## Decision

Evals, improvement and the red team live in their own app (port 5175) with a third issuer.

## Rationale

They change the agent's behaviour, so they sit apart from claims work (OWASP admin guidance, NIST SC-2).

Instead of: hiding pages by role.

## Implications

A third app and a third issuer. An engineer's token opens nothing in the claims apps.
