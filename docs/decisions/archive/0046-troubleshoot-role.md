# 0046. A read-only troubleshoot role in the bootstrap

**Status:** Superseded by [0117](../0117-landing-zone.md), 25 December 2026. Accepted 12 November 2026.

## Context

Finding a fault on AWS means reading logs and state.

## Decision

`travel-claims-troubleshoot` has `ReadOnlyAccess`, assumed through a `travel-claims-cli` user allowed nothing else, for an hour at a time. Agents troubleshoot with it; a prototype may read secrets but never prints or sends them (AGENTS.md rule 26).

## Rationale

A diagnosis needs logs and state, and the developer's own credentials could change anything.

Instead of: the developer's credentials.

## Implications

An agent can look and can't change anything.
