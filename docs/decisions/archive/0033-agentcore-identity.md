# 0033. Agent identity through AgentCore Identity

**Status:** Superseded by [0115](../0115-agent-access.md), 25 December 2026. Accepted 12 November 2026.

## Context

The api, the agent and the Copilot call each other, and a shared key would make them all one caller.

## Decision

Each app has a workload identity; the Anthropic key is in the token vault, readable only by the agent and Copilot; the api calls the runtime with a Cognito machine token; the Copilot's gateway checks the handler's own token.

## Rationale

No long-lived shared secret, and tool calls tied to a person.

Instead of: IAM-signed calls and the key in settings.

## Implications

Every call carries a short-lived token with a name on it. Cognito and the token vault are needed to start.
