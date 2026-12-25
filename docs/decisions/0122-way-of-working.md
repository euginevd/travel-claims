# 0122. Way of working

**Status:** Accepted, 25 December 2026

Replaces [0028](archive/0028-prototype-profile.md), [0052](archive/0052-gates-and-short-docs.md), [0056](archive/0056-merge-without-asking.md), [0086](archive/0086-threat-model-first.md), [0087](archive/0087-intent-first.md), [0098](archive/0098-ai-in-the-pipeline.md) and [0099](archive/0099-capture-the-practice.md).

## Context

This repo shows a practice for other teams to copy. A coding agent writes most of its changes, and some steps need a person, an account or money.

## Risks

The agent weakens a check meant to hold it, or a part that isn't running reads as if it is.

## Decision

- **Order:** the intent and the threat model come first, and code follows.
- **Prototype rules:** work stops at set gates. The agent can commit and merge once the checks pass, inside the limits in `AGENTS.md`.
- **Agent's limits:** changing a workflow, policy, cloud file or its own rules waits for a person. It can't approve its own work.
- **Before it stops:** the quick checks run on what it changed.
- **Done means:** the code, tests and runbook are here. It doesn't have to be running.
- **Off on purpose:** the agent's own GitHub identity, the AI review, model tests on pull requests, the second reviewer and the AWS deploy.

## Rationale

- Controls added after the code cost more and miss more.
- On made-up data, speed matters more than asking each time.
- Another team can copy a pattern that's proved for free.

## Alternatives

- **Ask before every commit:** slowed the build.
- **Run everything here:** adds cost and keys to look after, and proves little more.

## Implications

- While the agent uses a person's login, its limits are guardrails, not a boundary.
- Going to production needs a new decision, the threat model approved again, a second reviewer and each accepted risk settled.
- Nothing may claim to be deployed.

## Review

Look at this again before real data is used, or when another team adopts it.

Setting up the agent is in the [runbook](../runbooks/coding-agent.md).
