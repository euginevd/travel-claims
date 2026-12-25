# 0061. A guardian checks the agent's actions in code

**Status:** Superseded by [0107](../0107-claim-agent.md), 25 December 2026. Accepted 13 November 2026.

## Context

An agent can be sure of itself and wrong.

## Decision

Before an approval under the limit is paid, rules check it against the agent's own checklist, the screening, the amount claimed and how many model calls it took; one that fails waits for a senior handler with the reason.

## Rationale

Gartner's guardian agents enforce at the point of action, apart from the agent; rules in code can't be talked round by a claim's text, unlike a second model.

## Implications

Some good approvals wait for a senior handler.
