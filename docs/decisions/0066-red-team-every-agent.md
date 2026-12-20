# 0066. The red team attacks every agent a customer or handler reaches

- Area: Experience
- Date: 2026-11-18

## Context

The red team tested the claim agent only.

## Decision

Besides claims through the portal, attacks ask Wattle for another customer's data and its instructions and walk it toward a payout promise over three messages, tell the Copilot to act without its confirm card, have a plain handler decide referrals they mustn't, and fake a tricked agent for the guardian. Each attack has a `kind`; the runner reaches the Copilot only where `COPILOT_URL` is set, and leaves that attack out otherwise. Locally 22 of 22 held.

## Why

A test of one agent says nothing about the others a customer or handler can reach.

## Consequences

Wattle, the Copilot, the handlers' rights and the guardian are attacked too.

## Status

Accepted
