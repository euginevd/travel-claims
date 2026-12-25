# 0079. Dev, test and prod from the landing zone

**Status:** Superseded by [0117](../0117-landing-zone.md), 25 December 2026. Accepted 20 December 2026. Built as code; nothing is deployed. Decision 96 turns the prod jobs on behind a gate; prod is still never deployed from this repo

## Context

Decision 31 kept the project to one `dev` account of its own.

## Decision

The landing-zones repo vends the dev, test and prod accounts. Prod is code only and is never applied from this repo.

## Rationale

It's the model aml-agents uses, and an insurer needs to see how a release reaches production.

## Implications

The same Terraform serves three environments, each with its own settings, state and deploy role. It supersedes decision 31.
