# 0121. Release pipeline

**Status:** Accepted, 25 December 2026

Replaces [0008](archive/0008-free-security-tools.md), [0094](archive/0094-second-reviewer-by-design.md), [0095](archive/0095-signed-images-checked-digests.md) and [0096](archive/0096-prod-behind-a-gate.md).

## Context

Images were scanned, but nothing proved where one came from, and the newest would have been deployed next. The repo is public and has one owner.

## Risks

A tampered image is deployed, or one person releases to prod alone.

## Decision

- **Scans:** free tools check every change: Gitleaks, Semgrep, CodeQL, Trivy and Checkov.
- **Signing:** each image is signed, with a record of how it was built and what's in it. No signing key is kept.
- **Release check:** only an image with a good signature for its commit is deployed, by its exact digest. A revoked one is refused.
- **Prod:** its jobs need a second person's approval, and stop if that isn't set up.
- **Second reviewer:** designed, and off here because there's one owner.

## Rationale

- A signature counts only if something checks it at the deploy.
- With no key kept, there's none to steal.
- A rule in GitHub's settings can't be removed by a pull request.

## Alternatives

- **A paid scanner:** a public repo can't use a licensed account.

## Implications

- One person can still merge here, which is an accepted risk.
- Signatures are public, with the repo's name.
- The check is proved in GitHub's registry. The AWS path hasn't run.
- The web apps' files on AWS aren't signed yet.

## Review

Look at this again before the first AWS deploy, or when a second person joins.

A stolen signing workflow is covered in the [runbook](../runbooks/signer-compromised.md).
