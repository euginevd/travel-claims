# 0115. Agent access

**Status:** Accepted, 25 December 2026

Replaces [0033](archive/0033-agentcore-identity.md) and [0034](archive/0034-gateway-tool-rules.md).

## Context

The api, the agent and the Copilot call each other. A shared key would make them all look like one caller, and a fooled agent can ask for any tool it can reach.

## Risks

A fooled agent uses a tool it was never meant to have, and nobody can tell which one did it.

## Decision

- **Identity:** each app has its own, through AgentCore Identity. Calls carry a short-lived token.
- **The Copilot:** its gateway checks the handler's own token, so it can do only what that handler can.
- **Tools:** the claim agent may use all seven lookups, and the Copilot two. AgentCore Policy enforces it outside the model.
- **Record:** each model call is logged and kept for 30 days.

## Rationale

- No long-lived secret is shared.
- A rule outside the model can't be argued with.

## Alternatives

- **One key in the settings:** says nothing about who called.

## Implications

- A new tool needs a rule before an agent can use it.
- Cognito and the token vault have to be up for the apps to start.

## Review

Look at this again when an agent gets a tool that changes something.

The rules are in [Security](../spec/security.md).
