# 0008. Free security tools in the repo

**Status:** Superseded by [0121](../0121-release-pipeline.md), 25 December 2026. Accepted 8 November 2026.

## Context

Every change needs scanning, and the repo is public.

## Decision

Use free scanners in the pipeline.

## Rationale

A public repo can't use a licensed Wiz tenant.

Instead of: Wiz in the pipeline.

## Implications

The pipeline runs Gitleaks, Semgrep, CodeQL, Trivy and Checkov. A cloud security platform, where there is one, comes from the landing zone.
