# 0090. A deploy role that fits the Terraform

- Area: Platform
- Date: 2026-12-20

## Context

Decision 32 kept the deploy role wide while the services were still changing.

## Decision

The deploy role grants only what the units in `infra/aws/` use. A test fails if a service nobody uses comes back.

## Why

The design has settled, so the reason for a wide role has gone.

## Consequences

A new AWS service needs a bootstrap change in the same pull request (AGENTS.md rule 61). AgentCore, Cognito, DSQL and CloudFront still can't be limited to one project by name (trade-off 3). The narrower role hasn't been used for a deploy yet, so the first one may need a permission added. It supersedes decision 32.

## Status

Accepted
