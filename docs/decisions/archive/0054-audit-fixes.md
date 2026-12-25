# 0054. Audit fixes: money limits in code, a budget alert, a quality gate

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 13 November 2026.

## Context

An end-to-end audit of the app found gaps in money, access and tests.

## Decision

The AWS demo signs in only the plain test handler, never the senior one; an override pays at most what was claimed, within the plan's largest benefit; payments read the pause switch and approval limit locked; money is compared in cents; the bootstrap has the account's budget alert and no KMS key-tagging grants (the platform's key is used through a service-scoped grant); a manual `quality` workflow holds the agent to floors on the evaluation set and fails on any red-team attack not held; the browser tests run in CI on the Compose stack, with axe; the three web apps share sign-in, session, error and logo code in `packages/web-core`, and staff sign-in handles authenticator challenges by name, so MFA can be turned on without breaking it.

## Rationale

An end-to-end audit found each one.

Instead of: trusting a passer-by with the senior handler, and floats for money.

## Implications

The quality workflow is the release gate: it holds floors on the evaluation set and fails on any attack that gets through.
