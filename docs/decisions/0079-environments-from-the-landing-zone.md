# 0079. Dev, test and prod from the landing zone

- Area: Delivery
- Date: 2026-12-20

## Context

Decision 31 kept the project to one `dev` account of its own.

## Decision

The landing-zones repo vends the dev, test and prod accounts. Prod is code only and is never applied from this repo.

## Why

It's the model aml-agents uses, and an insurer needs to see how a release reaches production.

## Consequences

The same Terraform serves three environments, each with its own settings, state and deploy role. It supersedes decision 31.

## Status

Accepted. Built as code; nothing is deployed. Decision 96 turns the prod jobs on behind a gate; prod is still never deployed from this repo
