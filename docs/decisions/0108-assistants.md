# 0108. Assistants

**Status:** Accepted, 25 December 2026

Replaces [0024](archive/0024-copilot-confirm-cards.md) and [0053](archive/0053-portal-is-a-conversation.md).

## Context

Customers come with a question, not a menu in mind. The handlers' Copilot can act on claims, and it reads text that customers wrote.

## Risks

A model changes a claim or an account because of something it read.

## Decision

Neither assistant acts alone. A person has to confirm a card first.

- **Wattle, for customers:** the portal opens on the conversation. Wattle picks one action from a fixed list, and code fills the card from the customer's own records.
- **The Copilot, for handlers:** it acts only after the handler confirms, and remembers only that handler's preferences.

## Rationale

- Customers get one simple question at a time.
- A card built by code shows exactly what will change.

## Alternatives

- **Let the model call tools directly:** a customer's words could then change a claim.
- **Learn from past conversations:** the Copilot would remember what customers wrote.

## Implications

- Each action takes one more click.
- Every new action needs its own card.

## Review

Look at this again if people start confirming cards without reading them.

Both are in [Agents](../spec/agents.md).
