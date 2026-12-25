# 0095. Signed images, deployed by a checked digest

**Status:** Superseded by [0121](../0121-release-pipeline.md), 25 December 2026. Accepted 22 December 2026. Built as code: the GHCR proof runs in CI, and the ECR path hasn't run, as nothing is deployed

## Context

Every image was scanned and had its own SBOM before it reached ECR, but nothing vouched for where an image came from. The Lambda and AgentCore units deployed whatever image was newest in ECR, so anything pushed there, by any route, would have been deployed next.

## Decision

- **Sign.** A reusable workflow, `sign.yml`, signs each image with cosign, keyless, and attests its build record (SLSA build provenance) and its SBOM with GitHub's `actions/attest`. It runs in a job apart from the build, runs no project code, and before signing checks that the registry's image for the commit is the one the build pushed. ECR's images (`images.yml`) and the proof on GHCR (`supply-chain.yml`) are both signed by it, so the proof tests the real signer.
- **Check.** `scripts/verify-release.sh` is the release check. It passes an image only by digest, and only if it has a signature from `sign.yml` on main, for the commit it was built from and with GitHub as the issuer, plus a build record and SBOM attestation from the same workflow, made on GitHub's hosted runners. A digest listed in `.github/revoked-digests.txt` is denied even with a good signature, which is how images signed in a compromised window stop deploying ([runbook](../../runbooks/signer-compromised.md)). Anything else is denied.
- **Deploy.** Terraform takes each image's digest as the variable `image_digests`, validated as `sha256:` followed by 64 hex characters, and no longer looks up the newest image. The aws workflow's plan job finds the image built from the commit it's given, or with none given, the newest image that passes. It runs the release check and passes on only a digest that passes. The apply job checks the same images again before it applies, so a digest revoked while the plan waited for approval doesn't deploy. The plan is what applies, so the checked digest is what runs.
- **Prove.** `supply-chain.yml` builds the context image, pushes it to GHCR, has `sign.yml` sign it, and runs the release check seven ways. The signed image passes. These are all denied: an unsigned image, one signed by another workflow, one named by tag, one checked against another commit, one checked against another branch, and the signed image once revoked. Those denials stop at the signature, so the attestation half is proved on its own as well. The signed image's build record and SBOM pass with the check's own flags, and fail with the wrong commit, branch, signer workflow or attestation type. The results are kept as `evidence.json` for 90 days.

## Rationale

A signature only counts if something checks it, so the check sits where the deploy happens and Terraform can't skip it. Keyless signing leaves no signing key to steal or rotate: the identity is the workflow file on main. Sigstore's keyless signing is what most public projects use, and GitHub's attestations give SLSA Build Level 2 provenance without running a builder of our own. The proof runs on GHCR because this repo deploys nothing, and it uses the same signer and the same check as a deploy, so it tests the controls that matter.

## Implications

- **What's public.** The repo is public, so each signature is recorded in Sigstore's public log, Rekor, with the repo and workflow names, and anyone can verify it.
- **The plan role pulls images.** The read-only plan role can now pull the project's own images (manifests and layers only) to check their signatures. The bootstrap stack needs redeploying (AGENTS.md rule 61), and the landing zone's plan role needs the same grant.
- **The ECR lifecycle rule counts only commit-tagged images.** Signatures and attestations sit beside each image as untagged OCI referrers, so counting every image would have expired the images and kept their signatures.
- **Not tested on AWS.** The ECR path hasn't run on AWS yet, as nothing is deployed. Tags stay immutable, and that relies on ECR's OCI referrers support: a signer that fell back to tag-based storage would be refused on its second write. The first deploy will show whether it holds.
- **One extra permission.** The sign job asks for `packages: write` for the GHCR proof, so ECR's runs are granted it too, though they never use it. Splitting the job by registry would remove it.
- **Not covered yet.** The four static web apps on S3 aren't signed. A Kubernetes admission check now verifies the same identity where images run ([decision 97](0097-kubernetes-gitops.md)).
