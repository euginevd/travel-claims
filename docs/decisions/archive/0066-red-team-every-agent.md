# 0066. The red team attacks every agent a customer or handler reaches

**Status:** Superseded by [0110](../0110-red-team.md), 25 December 2026. Accepted 18 November 2026.

## Context

The red team tested the claim agent only.

## Decision

Besides claims through the portal, attacks ask Wattle for another customer's data and its instructions and walk it toward a payout promise over three messages, tell the Copilot to act without its confirm card, have a plain handler decide referrals they mustn't, and fake a tricked agent for the guardian. Each attack has a `kind`; the runner reaches the Copilot only where `COPILOT_URL` is set, and leaves that attack out otherwise. Locally 22 of 22 held.

## Rationale

A test of one agent says nothing about the others a customer or handler can reach.

## Implications

Wattle, the Copilot, the handlers' rights and the guardian are attacked too.
