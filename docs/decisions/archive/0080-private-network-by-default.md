# 0080. Private network by default

**Status:** Superseded by [0118](../0118-network.md), 25 December 2026. Accepted 20 December 2026. Built as code; nothing is deployed

## Context

Decision 36 built the private network and left it off to save money.

## Decision

The functions and the agent run in the landing zone's private subnets, with VPC endpoints and no internet route.

## Rationale

It's what an insurer runs.

## Implications

The network is the main fixed cost, and the landing zone carries it. Standalone (decision 82) may still turn it off.
