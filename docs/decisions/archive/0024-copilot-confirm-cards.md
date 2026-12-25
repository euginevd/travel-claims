# 0024. The Copilot acts only on a confirm card, and remembers preferences only

**Status:** Superseded by [0108](../0108-assistants.md), 25 December 2026. Accepted 11 November 2026.

## Context

The Copilot can act on claims for a handler, and it reads text customers wrote.

## Decision

The Copilot acts only after the handler confirms a card, and remembers only the handler's own preferences.

## Rationale

Dispatches and send-backs change claims, so each waits on a card; memory is the handler's own notes, never a customer's words (R28).

Instead of: direct tool calls, or extraction over conversations.

## Implications

Each action takes the handler one more click.
