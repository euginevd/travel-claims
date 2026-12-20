# 0069. The daily budget can be lowered, never raised past A$5

- Area: Delivery
- Date: 2026-11-18

## Context

Model calls are a real bill, and anyone can sign in as the demo's engineer.

## Decision

Engineers still set it, on Cost, and lowering it still switches the agent off, audited; the api refuses more than `MAX_BUDGET`, the default, and clamps a stored value to it. It counts the claim agent's model calls only (not Wattle's, the Copilot's or the drafting assistant's), and A$5 every day would still pass the month's US$20 (about A$30), so the AWS budget alert stays the backstop.

## Why

Model calls on `dev` are a real bill, and the shared test engineer could lift the cap to A$1,000 a day.

Instead of: moving the budget to a senior handler, which puts a cost control outside the console that reports cost.

## Consequences

The cap is in code. Raising it is a pull request.

## Status

Accepted
