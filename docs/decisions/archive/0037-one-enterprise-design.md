# 0037. One enterprise design; Docker only for local tests

**Status:** Superseded by [0116](../0116-hosting.md), 25 December 2026. Accepted 12 November 2026.

## Context

Tiers made one app look like several.

## Decision

The repo holds one AWS design in `infra/aws/`, deployed here to `dev`; Docker Compose runs the same apps locally.

## Rationale

Tiers read as two products.

Instead of: tiers (14, 27, 29).

## Implications

One set of Terraform to keep right. Decision 79 adds test and prod to it.
