# 0008. Free security tools in the repo

- Area: Delivery
- Date: 2026-11-08

## Context

Every change needs scanning, and the repo is public.

## Decision

Use free scanners in the pipeline.

## Why

A public repo can't use a licensed Wiz tenant.

Instead of: Wiz in the pipeline.

## Consequences

The pipeline runs Gitleaks, Semgrep, CodeQL, Trivy and Checkov. A cloud security platform, where there is one, comes from the landing zone.

## Status

Accepted
