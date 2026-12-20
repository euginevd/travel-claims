---
type: runbook
owner: AI engineers
status: active
last-reviewed: 2026-12-20
---

# Roll back an agent, instruction or model version

## When to use

The agent's decisions got worse after a new version: overrides are up, the exam dropped, or a guardrail fires more than usual.

## Who runs it

An AI engineer. A release built from code also needs a reviewed pull request.

## Steps

The agent's instructions, model and effort are one numbered version, so one step puts them all back.

1. AI console, **Govern > Versions**. If an improvement round is open, stop it first.
2. Open **Roll back to an earlier version**. Pick the last good one: only versions that passed the exam and the red team are listed.
3. Say why, then select **Roll back**.

If the fault came from code (a tool, a payout rule, an app):

1. Run `git revert <commit>` on a branch and open a pull request.
2. Merge it once the checks pass. The pipeline builds and deploys it where deploys are switched on.

## How to confirm it worked

- **Versions** shows the earlier version in use.
- The audit log has the change, with the version before it and your reason.
- New claims name the restored version on their **Trace**.
- The next exam run is back at its old score.

## How to undo it

Roll forward the same way: pick the newer version. Fix what was wrong with it first, in an improvement round, so it passes the exam again.

## Who to tell

The senior handlers, so they know which claims to look at again. Claims decided by the bad version keep its number, so they can be found on the Trace page.
