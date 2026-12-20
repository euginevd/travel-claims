# 0059. The console is an AI control plane

- Area: Experience
- Date: 2026-11-13

## Context

The console had grown past evals.

## Decision

Renamed from the AI assurance console and organised by the field's four jobs: Observe, Evaluate, Secure, Govern, with the agent and payouts switches and an alerts bell on every page. It gains an output guard, a daily budget that switches the agent off, alerts and shadow tests.

## Why

Vendors (Fiddler, Microsoft Agent 365, Openlayer) call this combination a control plane, and an engineer reviewing the project recognises it; each addition closes a gap from the industry's capability list, in code, with no new service.

## Consequences

Four sections: Observe, Evaluate, Secure and Govern.

## Status

Accepted
