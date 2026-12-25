# 0056. A prototype commits, pushes, opens and merges its PR without asking

**Status:** Superseded by [0122](../0122-way-of-working.md), 25 December 2026. Accepted 13 November 2026.

## Context

Waiting for a yes on every commit slowed the build.

## Decision

As sdlc-template now has it: within the limits in `AGENTS.md` rule 12, the agent decides what production would ask about, records it here and reports it; production still waits to be asked. `.claude/settings.json` enforces the floor (no force-push, `--no-verify`, `terraform apply`, ruleset edits or PR approvals) and turns off AI attribution lines (rule 29).

## Rationale

The owner chose the template's model. Replaces decision 52's "only when asked".

Instead of: asking before each commit and push.

## Implications

The agent merges on green checks. The limits in `AGENTS.md` and `.claude/settings.json` still hold.
