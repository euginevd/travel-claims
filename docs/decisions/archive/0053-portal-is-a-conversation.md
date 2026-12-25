# 0053. The customer portal is a conversation

**Status:** Superseded by [0108](../0108-assistants.md), 25 December 2026. Accepted 13 November 2026.

## Context

Customers come with a question, not a menu in mind.

## Decision

Wattle is the home screen, with an at-a-glance row of claims, cover and payouts; Messages, Claims and Settings open in one side panel. The model never acts: its reply names one action from a fixed list, code fills the card from the customer's own records, and only the customer's tap changes anything (threat R31).

## Rationale

Customer first and minimal, one question at a time, without giving a model the power to act.

## Implications

Every action in the portal needs a card built by code.
