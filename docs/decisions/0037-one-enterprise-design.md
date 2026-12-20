# 0037. One enterprise design; Docker only for local tests

- Area: Platform
- Date: 2026-11-12

## Context

Tiers made one app look like several.

## Decision

The repo holds one AWS design in `infra/aws/`, deployed here to `dev`; Docker Compose runs the same apps locally.

## Why

Tiers read as two products.

Instead of: tiers (14, 27, 29).

## Consequences

One set of Terraform to keep right. Decision 79 adds test and prod to it.

## Status

Accepted
