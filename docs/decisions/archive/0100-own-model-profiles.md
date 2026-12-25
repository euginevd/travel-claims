# 0100. The app makes its own model profiles

**Status:** Superseded by [0114](../0114-models-and-receipts.md), 25 December 2026. Accepted 22 December 2026.

## Context

The landing zone vended one inference profile per app, copied from Sonnet. This app also calls Haiku and Opus, and those calls landed on Australia's shared profiles, where the bill can't tell apps apart. The landing zone's next blueprint stops vending a profile and leaves them to each app (its decision aws/0026).

## Decision

The `guardrail` unit makes one profile per model the landing zone approves: Sonnet, Haiku and Opus. Each is copied from the model's `au.` profile, so calls still stay in Australia. They're named `tcla-<env>-syd-<model>`, and the units that call models find them by that name.

A standalone account makes none and calls Australia's profiles directly.

## Rationale

The `guardrail` unit already holds what's shared by everything that calls Bedrock, so the profiles exist once per account rather than once per unit.

The profiles carry the landing zone's tags. Its deploy role refuses a profile without the account's app code, environment and cost centre.

## Implications

- Model spend splits by app, environment, cost centre and model.
- The `guardrail` unit applies before `agent`, `functions` and `kubernetes`. If it hasn't, their plans stop and say so.
- Fable isn't on the landing zone's approved list, so Compare doesn't offer it there. It still does in a standalone account.
- This version works on the old blueprint and the new one, so the tenants can move at any time after it.
