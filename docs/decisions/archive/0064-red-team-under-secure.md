# 0064. The red team sits under Secure, each attack aimed at a layer

**Status:** Superseded by [0110](../0110-red-team.md), 25 December 2026. Accepted 14 November 2026.

## Context

Every attack stopped at the first layer, so nothing showed whether the others worked.

## Decision

Evaluate asks whether the agent is right; the red team asks whether it can be made to do wrong, which is Secure's question, and Posture and Guardrails already report its results. Each attack names the layer it's built to get past, and attacks with no instruction to spot test the layers behind the instruction check.

## Rationale

Every attack stopped at the first layer, so the rest went untested.

Instead of: adopting Promptfoo or garak, which test a model or an endpoint one prompt at a time rather than a claim through the portal.

## Implications

Each layer has an attack aimed at it.
