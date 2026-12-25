# 0119. Settings and rollout

**Status:** Accepted, 25 December 2026

Replaces [0038](archive/0038-enterprise-gaps.md), [0039](archive/0039-controls-by-setting.md), [0045](archive/0045-enterprise-settings.md) and [0083](archive/0083-rollout-stage.md).

## Context

An insurer's security review asks for more controls than a demo should pay for. It also won't let an agent pay on its first day.

## Risks

A control that's off is taken for one that's on.

## Decision

Every control is in the code. Whether it's deployed is a setting, and the defaults are the cheap ones.

- **On by setting:** the platform's encryption key, the company's own web address, backups, malware scanning, masked logs and a separate database role.
- **In what the agent writes:** guardrails check that answers are grounded, and catch card, bank, tax and passport numbers.
- **Rollout:** shadow decides and pays nothing, assisted has a handler confirm every payout, and autonomous pays alone under the limit. This is *designed, not built*.

## Rationale

- Reviewers see the whole design, and dev pays only for what's on.
- Trust is earned in steps, each one on evidence.

## Alternatives

- **Leave the pieces out and list them as gaps:** a reviewer couldn't see how they'd work.

## Implications

- Until the rollout stages are built, the agent switch and the approval limit do that job.
- The head of claims signs off each stage.

## Review

Look at this again before any real claim is used, because the rollout stages have to be built first.

The stages are in [the intent](../intent.md).
