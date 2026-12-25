# 0096. The prod jobs are on, behind a gate

**Status:** Superseded by [0121](../0121-release-pipeline.md), 25 December 2026. Accepted 22 December 2026. Built as code, and never run here

## Context

Decision 79 kept prod as code only, switched off twice: by the unset `PROJECT_NAME`, and by `false &&` in both prod jobs in `promote.yml`. The `false &&` protected nothing that mattered, and it meant a team copying the design would have to edit the workflow to use it, while the release path itself was never checked.

## Decision

- **The prod jobs are on in the file.** Both prod jobs in `promote.yml` run once `PROJECT_NAME` is set.
- **The prod gate.** A `prod-gate` job runs between the exam and the prod jobs. It reads the prod GitHub environment's settings and stops the release unless the environment needs at least one reviewer, refuses self-review and doesn't let admins bypass it. So the person who started the release can't approve it, even as the repo's owner. `REVIEWER=<login> bash scripts/protect-main.sh production` sets that up (decision 94).
- **One commit, test to prod.** Test and prod each deploy the images built from the release's commit, and only once each passes the release check (decision 95).

## Rationale

A guard that lives in GitHub's settings can't be removed by editing a workflow file in a pull request. Removing `false &&` lets the real release path be read and tested as it would run.

## Implications

This repo still never deploys: `PROJECT_NAME` isn't set, and AGENTS.md rule 27 forbids setting it. A copy that sets it reaches prod only after the exam on test, and only with a second person's approval. Decision 79 stands for everything else.
