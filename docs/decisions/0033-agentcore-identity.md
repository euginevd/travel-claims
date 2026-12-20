# 0033. Agent identity through AgentCore Identity

- Area: Build
- Date: 2026-11-12

## Context

The api, the agent and the Copilot call each other, and a shared key would make them all one caller.

## Decision

Each app has a workload identity; the Anthropic key is in the token vault, readable only by the agent and Copilot; the api calls the runtime with a Cognito machine token; the Copilot's gateway checks the handler's own token.

## Why

No long-lived shared secret, and tool calls tied to a person.

Instead of: IAM-signed calls and the key in settings.

## Consequences

Every call carries a short-lived token with a name on it. Cognito and the token vault are needed to start.

## Status

Accepted
