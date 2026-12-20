# 0046. A read-only troubleshoot role in the bootstrap

- Area: Platform
- Date: 2026-11-12

## Context

Finding a fault on AWS means reading logs and state.

## Decision

`travel-claims-troubleshoot` has `ReadOnlyAccess`, assumed through a `travel-claims-cli` user allowed nothing else, for an hour at a time. Agents troubleshoot with it; a prototype may read secrets but never prints or sends them (AGENTS.md rule 26).

## Why

A diagnosis needs logs and state, and the developer's own credentials could change anything.

Instead of: the developer's credentials.

## Consequences

An agent can look and can't change anything.

## Status

Accepted
