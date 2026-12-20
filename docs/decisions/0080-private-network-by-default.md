# 0080. Private network by default

- Area: Delivery
- Date: 2026-12-20

## Context

Decision 36 built the private network and left it off to save money.

## Decision

The functions and the agent run in the landing zone's private subnets, with VPC endpoints and no internet route.

## Why

It's what an insurer runs.

## Consequences

The network is the main fixed cost, and the landing zone carries it. Standalone (decision 82) may still turn it off.

## Status

Accepted. Not built yet: [#168](https://github.com/euginevd/travel-claims/issues/168)
