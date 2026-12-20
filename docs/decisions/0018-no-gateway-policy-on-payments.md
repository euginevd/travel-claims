# 0018. No Gateway policy on payments

- Area: Agents
- Date: 2026-11-10

## Context

Gateway can apply tool rules, and payments look like the obvious thing to guard there.

## Decision

Payments aren't a tool, so Gateway has no policy for them.

## Why

The model can't reach a payment; code pays after the api checks the limit and kill switch (decision 4, R2, R21).

Instead of: adding one anyway.

## Consequences

Payment rules live in one place, the api, with their own tests.

## Status

Accepted
