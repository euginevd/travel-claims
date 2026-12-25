# 0099. A reference that captures the practice, not a running service

**Status:** Superseded by [0122](../0122-way-of-working.md), 25 December 2026. Accepted 22 December 2026.

## Context

travel-claims shows DevSecOps end to end as working code: the pipeline, signing, admission, GitOps, the cloud units and the coding agent's controls. Some steps can only be done by a person, or cost money while they run. These are the agent's GitHub App and its key, rerunning `scripts/protect-main.sh`, the review and eval keys, a second reviewer, the AWS deploy and the EKS cluster. Listed as "not set up", they read as unfinished work.

## Decision

The repo's job is to capture the practice. A part counts as done when its code, its tests and the runbook to switch it on are in the repo. It doesn't have to be running here. Steps that need a person, an account or money stay off on purpose, and nobody plans to do them:

- the coding agent's GitHub App, `AGENT_APP_SLUG`, the review key, `MODEL_EVALS` and the rerun of `protect-main.sh` (decision 98);
- a second reviewer (decision 94);
- the AWS deploy, the prod release jobs and the EKS cluster (decisions 95 to 97).

## Rationale

The value is a pattern another team can copy and run, proved where it can be proved for free: in CI, on a kind cluster that lives for one run. Running the person-only steps on a one-owner prototype would add cost and a key to look after, and wouldn't prove anything the CI runs don't.

## Implications

- Status words say what's true. "Verified" means a CI run proves it. "Built, not on yet" means the code and runbook exist and the part is off by this decision. Nothing claims to be deployed.
- The runbooks stay complete, so a team that adopts the practice can switch each part on without reading the code.
- The limits in decisions 94 and 98 still apply wherever the practice runs. For example, the agent's controls hold only when it runs without the person's login.
