# 0043. API Gateway as a REST API with its own WAF

- Area: Platform
- Date: 2026-11-12

## Context

An HTTP API can't carry a WAF.

## Decision

With `API_GATEWAY=true`, a regional REST API with AWS managed rules, a rate limit, Cognito authorizers, throttling and access logs; off here.

## Why

An HTTP API can't carry a WAF, so callers skipping CloudFront skipped its rules.

Instead of: an HTTP API.

## Consequences

A REST API costs more per request and is set by `API_GATEWAY`.

## Status

Accepted
