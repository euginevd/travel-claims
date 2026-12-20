# 0093. The agent's decisions and payments are in the audit log

- Area: Build
- Date: 2026-12-20

## Context

The audit log held what people did: overrides, switches and settings. What the agent decided and paid was only on the claim, and a later decision or a demo reset could replace it.

## Decision

Every decision the agent makes and every payment on a live claim is written once as its own record, and sealed like the rest of the log.

## Why

The agent moves money, so its own actions need the strongest record. An auditor can count a week's decisions and payments from one place.

## Consequences

The console's last-7-days figures can be checked against the log, with four differences. The log lists every action, so a claim sent back and decided again is there twice. It includes payments a person signed off, marked as such. It keeps claims a demo reset has cleared. A claim the agent left without deciding is in the figures only. The page shows the newest 100 decisions and payments. Evaluation copies and the red team's claims stay out, as they have their own reports. Decisions made before this change aren't added.

## Status

Accepted
