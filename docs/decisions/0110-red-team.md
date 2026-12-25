# 0110. Red team

**Status:** Accepted, 25 December 2026

Replaces [0064](archive/0064-red-team-under-secure.md), [0066](archive/0066-red-team-every-agent.md) and [0070](archive/0070-four-frameworks.md).

## Context

Every attack used to stop at the first layer, and only the claim agent was tested. OWASP also updated its lists of AI risks in 2026.

## Risks

A control is trusted that has never been tested.

## Decision

The red team attacks everything a customer or handler can reach: the claim agent, Wattle, the Copilot, handlers' rights and the guardian.

- **Aim:** each attack names the layer it's built to get past.
- **Coverage:** the console maps results to four lists: OWASP's for language models, agents and tool servers, and the Cloud Security Alliance's MAESTRO.
- **Status:** code works out each risk's status from the latest run.
- **Where it sits:** under Secure in the console, not Evaluate.

## Rationale

- A test of one agent says nothing about the others.
- Evaluate asks whether the agent is right. The red team asks whether it can be made to do wrong.
- Engineers compare against the published lists.

## Alternatives

- **Promptfoo or garak:** they test one prompt at a time, not a claim through the portal.
- **A vendor's coverage score:** doesn't show which control was tested.

## Implications

- A new agent, tool or layer needs its own attack.
- The Copilot's attack is left out where the runner can't reach the Copilot.
- A report that names the wrong unpaid claim still passes the check on red-team reports ([#180](https://github.com/euginevd/travel-claims/issues/180)).

## Review

Look at this again when an attack gets through, or one of the lists changes.

The mappings are in [Security](../spec/security.md).
