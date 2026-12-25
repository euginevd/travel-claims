# 0057. The handlers' dashboard leads with the agent, and the agent waits to be switched on

**Status:** Superseded by [0112](../0112-design.md), 25 December 2026. Accepted 13 November 2026.

## Context

Handlers need to know what the agent did and what it needs from them.

## Decision

Today replaces the queue page: Wattle's brief, figures to act on and the claims that need you, each with why; a claim opens on the agent's verdict and the one action it needs, the evidence in tabs. Any handler decides a referral within the approval limit (R32). A senior handler's switch turns the agent on for the live queue, replacing Dispatch; the demo starts with it off, so the queue can be watched as it works, and Settings resets the demo by ticks.

## Rationale

The portal's standard (one thing at a time) for the people who check the agent, and a demo that shows the agent working rather than its results.

## Implications

The agent is off until a senior handler turns it on, and off sends every claim to people.
