# 0036. A private network by setting

- Area: Platform
- Date: 2026-11-12

## Context

Insurers run workloads with no route to the internet.

## Decision

`NETWORK_MODE=private` runs the functions and runtime in the platform's subnets (`/platform/network/*`) with VPC endpoints and egress on HTTPS and PostgreSQL only; `public`, the default since 39, builds no network.

## Why

The design shows what an insurer runs; cost is a deploy-time choice.

Instead of: a VPC in each unit.

## Consequences

The design works with and without a private network.

## Status

Accepted. The default changes with [0080](0080-private-network-by-default.md)
