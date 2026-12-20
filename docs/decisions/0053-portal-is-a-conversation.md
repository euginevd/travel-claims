# 0053. The customer portal is a conversation

- Area: Experience
- Date: 2026-11-13

## Context

Customers come with a question, not a menu in mind.

## Decision

Wattle is the home screen, with an at-a-glance row of claims, cover and payouts; Messages, Claims and Settings open in one side panel. The model never acts: its reply names one action from a fixed list, code fills the card from the customer's own records, and only the customer's tap changes anything (threat R31).

## Why

Customer first and minimal, one question at a time, without giving a model the power to act.

## Consequences

Every action in the portal needs a card built by code.

## Status

Accepted
