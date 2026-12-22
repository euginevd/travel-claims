---
type: runbook
owner: Platform team
status: active
last-reviewed: 2026-12-22
---

# Signer compromised, or an image must not deploy

## When to use

Someone may have changed the sign workflow, run it on something it shouldn't sign, or abused its GitHub identity. Or a signed image must not run again, such as one with a flaw found after release.

## Who runs it

The platform team runs it, and the security team approves. In an incident, either can stop deploys first and review after.

## Steps

The release check trusts one identity: `.github/workflows/sign.yml` on main (decision 95). There's no signing key to revoke. Trust ends when the workflow is fixed and the images signed in the window are revoked.

1. Stop deploys: `gh workflow disable images.yml`, `gh workflow disable aws.yml` and `gh workflow disable promote.yml`.
2. Find the window. Check the history of the sign workflow and the release check (`git log -p -- .github/workflows/sign.yml scripts/verify-release.sh .github/revoked-digests.txt`), and the repo's audit log for changes to rulesets, environments and Actions settings.
3. List what was signed in the window: `gh run list --workflow images.yml --created '>=<start date>'`, and each run's summary names the digests it signed. Sigstore's public log has every signature too. Search it by the identity `https://github.com/<repo>/.github/workflows/sign.yml@refs/heads/main`.
4. Revoke each of those digests. In a pull request, add a line per digest to `.github/revoked-digests.txt`: the digest, then why and when. Add the same digests to the `revoked` list in `deploy/k8s/policies/admission.yaml`, so a cluster refuses them too (decision 97; a test fails if the two differ). Merge it.
5. Fix the cause in the same pull request: revert the sign workflow, and tighten whatever let the change through.
6. If a revoked image is running, deploy a known-good one: run `images.yml` from a clean commit, then `aws.yml` with that commit. Delete the revoked images from ECR so they can't be pulled again.
7. Turn the workflows back on with `gh workflow enable`.

## How to confirm it worked

- `bash scripts/verify-release.sh <name@digest> <commit>` prints `DENY ... revoked` for each revoked digest.
- The supply-chain workflow passes on main, so the check still allows a properly signed image and denies the rest.
- The Lambda functions and the AgentCore runtime run digests that aren't on the list (Lambda console, the function's image URI).

## How to undo it

To allow a revoked digest again, remove its line in a reviewed pull request. Only do it once the security team agrees the image is safe.

## Who to tell

The security team at once. The AI engineers and the senior handlers if a running image was replaced.
