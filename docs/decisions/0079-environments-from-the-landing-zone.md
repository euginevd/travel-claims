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

Accepted. Not built yet: [#167](https://github.com/euginevd/travel-claims/issues/167), [#168](https://github.com/euginevd/travel-claims/issues/168) and [#170](https://github.com/euginevd/travel-claims/issues/170)
