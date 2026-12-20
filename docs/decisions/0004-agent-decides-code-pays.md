# 0004. The agent decides; code pays

- Area: Agents
- Date: 2026-11-08

## Context

The claim agent reads text customers write, so anyone can try to talk it into a payment.

## Decision

The agent records a decision. Deterministic code works out the payout, checks the limits and pays, once at most.

## Why

A model can be talked into a wrong answer, so limits and payments sit where no prompt reaches (spec 20).

Instead of: the agent calling the payment API.

## Consequences

The worst a fooled agent can do is record a wrong decision. The limit, the pause switch and the guardian still stand before any money moves.

## Status

Accepted
