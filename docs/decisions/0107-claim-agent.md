# 0107. Claim agent

**Status:** Accepted, 25 December 2026

Replaces [0016](archive/0016-heartbeats-for-stalled-claims.md), [0017](archive/0017-agentcore-scope.md) and [0061](archive/0061-guardian-in-code.md).

## Context

An agent can be sure of itself and wrong, or stop partway through a claim. AgentCore's memory, knowledge base and code sandbox are each a way in for an attacker.

## Risks

A claim is paid on a confident mistake, or sits stuck with nobody noticing.

## Decision

- **Guardian:** before code pays a claim under the limit, rules check it against the agent's checklist, the screening, the amount and how many model calls it took. One that fails waits for a senior handler.
- **Memory:** only records the agent writes, kept apart for each customer.
- **Knowledge base:** the policy wording, one document for each section.
- **Running code:** built, and off until it can run on a private network.
- **Stalled claims:** the agent signals every 20 seconds. After 90 seconds of silence, the claim can be retried.

## Rationale

- Rules in code can't be talked round by a claim's text, but a second model can.
- No model reads a customer's words into memory.
- The agent saves every step, so a stall only needs noticing.

## Alternatives

- **Let AgentCore pull memories from conversations:** customers' words would end up in memory.
- **A job queue for stalled claims:** more to run, for something the saved steps already solve.

## Implications

- Some good approvals wait for a senior handler.
- A retried claim carries on from its saved steps.

## Review

Look at this again if the code sandbox can run privately, or the guardian holds too many good claims.

The agent is in [Agents](../spec/agents.md).
