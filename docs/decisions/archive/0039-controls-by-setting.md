# 0039. Every control in code, each deployed by a setting

**Status:** Superseded by [0119](../0119-settings-and-rollout.md), 25 December 2026. Accepted 12 November 2026.

## Context

The full set of controls costs more than a demo should.

## Decision

Whether a piece is deployed is a cost setting, never a missing file; defaults are the cheap ones (`NETWORK_MODE=public`, `EVALUATION_SAMPLING=0`, `API_GATEWAY=false`). Names in Parameter Store, secrets in Secrets Manager.

## Rationale

Reviewers see the whole design, and `dev` pays only for what's on.

Instead of: leaving pieces out.

## Implications

Reviewers read the whole design. What runs is a choice in a settings file.
