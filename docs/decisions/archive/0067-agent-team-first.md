# 0067. The Overview puts the agent team first

**Status:** Superseded by [0111](../0111-ai-console.md), 25 December 2026. Accepted 18 November 2026.

## Context

Engineers want to see the agents working, not only their scores.

## Decision

Nine AI agents as personas and a live feed of what they do lead the control plane's home; the verdict's evidence sits in one row beneath, and the map, the releases and what needs attention are a link or a fold away. The feed carries a tool's name, the claim id and the time only, never arguments or a claim's words, so AI engineers see how the agents work and not the customers' data. What 250,000 claims a day would need is in [the platform spec](../../spec/platform.md#10-at-scale), not a screen: people, not agents, are the bottleneck.

## Rationale

The page answers what the agents are doing now before it asks anyone to read a score.

## Implications

The feed shows what an agent did and never a customer's words.
