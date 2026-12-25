# 0017. AgentCore's scope

**Status:** Superseded by [0107](../0107-claim-agent.md), 25 December 2026. Accepted 10 November 2026.

## Context

AgentCore offers memory, a knowledge base and a code sandbox, and each is a way in for an attacker.

## Decision

Memory holds records the agent writes, one namespace per customer, with no extraction (R20); the Knowledge Base holds the policy wording, one document per section; code execution with MCP is built but off until a VPC-mode interpreter (R24).

## Rationale

No model reads customers' words into memory, and a sandbox with public network could leak.

Instead of: extraction strategies, or code execution on.

## Implications

Memory is plainer than it could be, and code execution waits on a private interpreter.
