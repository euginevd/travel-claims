# 0034. Tool rules, no context URL, and a model-call audit trail

- Area: Build
- Date: 2026-11-12

## Context

A fooled agent can ask for any tool it can reach.

## Decision

Gateways call the context server by ARN; an AgentCore Policy engine allows the agent all seven lookups and the Copilot two; Bedrock invocation logs are kept 30 days.

## Why

A URL fewer, tool rules the model can't argue past, and a record of each AI decision.

Instead of: an IAM-only URL and no record.

## Consequences

A new tool needs a Cedar rule before an agent can call it.

## Status

Accepted
