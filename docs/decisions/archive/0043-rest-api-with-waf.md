# 0043. API Gateway as a REST API with its own WAF

**Status:** Superseded by [0118](../0118-network.md), 25 December 2026. Accepted 12 November 2026.

## Context

An HTTP API can't carry a WAF.

## Decision

With `API_GATEWAY=true`, a regional REST API with AWS managed rules, a rate limit, Cognito authorizers, throttling and access logs; off here.

## Rationale

An HTTP API can't carry a WAF, so callers skipping CloudFront skipped its rules.

Instead of: an HTTP API.

## Implications

A REST API costs more per request and is set by `API_GATEWAY`.
