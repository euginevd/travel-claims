# 0097. Kubernetes as a second runtime, deployed by Argo CD and admitted only if signed

- Area: Delivery
- Date: 2026-12-22

## Context

The app runs on Lambda and AgentCore on AWS, and on Docker Compose on a laptop. Decision 95 signs every image and checks the signature before Terraform deploys it, but nothing checks an image where it runs, and nothing shows the pattern most platform teams run: Kubernetes, deployed from Git by a GitOps controller, with admission control in front of it. The project is a reference for DevSecOps end to end, so that pattern belongs here, as working code proved in CI.

## Decision

- **The app on Kubernetes.** `deploy/k8s/app` is the whole app as Kustomize: the nine services of `docker-compose.yml` (the database, api, context, agent, Copilot and four web apps), each with its probes, requests and limits, a read-only root, no capabilities, no service account token, and network policies that allow only the calls Compose's services make. Overlays say where it runs: `kind` for CI and `eks` for AWS. Images are named `undercover/<app>` with no tag or digest, so as written nothing can run.
- **Admission.** `deploy/k8s/policies` decides what the `undercover` namespace admits, using Kubernetes' own controls where they're enough and Kyverno where they're not:
  - Pod Security `restricted` on the namespace: no root, no privilege escalation, no capabilities, a seccomp profile.
  - Three ValidatingAdmissionPolicies (CEL, in the API server): images only by digest, only from the project's registry or the one pinned database image; a read-only root, memory limits and requests on every container; and changes only through Git. The last refuses any change to the app's objects unless it comes from Argo CD's controller, Kubernetes' own controllers, or the break-glass group; a cluster admin is refused too.
  - A Kyverno ImageValidatingPolicy: a pod runs one of the project's images only if `sign.yml` signed it (keyless, GitHub's OIDC, logged in Rekor) and attested its build record (SLSA provenance) and SBOM, the identity and attestations the release check needs (decision 95). On EKS only main's runs are trusted; on kind, pull requests' runs as well, so a pull request is proved before it merges.
- **GitOps.** Argo CD syncs two Applications from this repo, with automated sync, prune and self-heal: the policies first, in a `platform` project, then the app, in an `undercover` project that can write only the app's own kinds in its namespace. The app can't loosen its own rules, and a hand change is put back within seconds.
- **Release.** `scripts/k8s-release.sh` runs the release check (`verify-release.sh`) on each image built for the commit and only then gives Argo CD the digests, as the Application's Kustomize image overrides. The digest that runs is the one that was checked, and admission checks the signature again where it runs.
- **Proof.** `.github/workflows/kubernetes.yml` builds the eight images, pushes them to GHCR, has `sign.yml` sign each, then on a kind cluster installs Kyverno and Argo CD (each manifest checked against a pinned SHA-256), syncs the policies and the app from the commit under test, runs the browser tests against it, and proves the rules both ways (`scripts/prove-k8s.sh`). A signed, hardened pod is admitted. These are refused, each by the rule it breaks: an unsigned image, one signed by another workflow, one named by tag, one from another registry, a pod running as root, and one with a writable root. A cluster admin's scale, image swap and setting change are refused, and a break-glass change is undone by Argo CD. The results are kept as `k8s-evidence.json` for 90 days.
- **EKS.** `infra/aws/kubernetes` is the cluster on AWS, and `deploy/k8s/eks` with `deploy/argocd/eks` what runs on it: ECR's images, main's identity only. Implemented, not deployed.

## Why

GitOps makes Git the only way in: what runs is what was reviewed and merged, a change by hand doesn't last, and the history is the audit trail. Admission control is the last check, where the image actually runs, so an image that skipped the pipeline is refused whoever deploys it. Kubernetes' built-in Pod Security and ValidatingAdmissionPolicies need no extra component, so they carry what they can; Kyverno is there for what they can't do, verifying signatures and attestations. Separating the policies from the app in Argo CD means the team that ships the app can't switch off the rules it's held to. kind gives a real Kubernetes API server in CI for free, so every rule is proved on each change rather than described.

## Consequences

- **The digest is set at release, not committed.** Git holds the manifests and the policies; the digest for each app is the Application's parameter, set only after the release check, as Argo CD Image Updater's `argocd` write-back mode does. Writing each release back to Git as a commit would make Git the record of what runs too, at the cost of a bot with write access to the repo.
- **Admission can't know the commit.** The Kyverno policy checks the signer and the attestations, not which commit should be running; the release check does that before Argo CD hears of a digest.
- **Secrets aren't in Git.** On kind the workflow makes the Secret from throwaway values; on EKS it would come from Secrets Manager, which the app already reads (`APP_SECRET`).
- **Break-glass is a group, not a bypass.** Its members can change things by hand in an incident; Argo CD undoes the change unless self-heal is paused, and the API server's audit log names who made it.
- **The policies can't guard themselves.** Kubernetes exempts admission objects from admission policies, so who may change the rules is a matter of RBAC and the `platform` project.
- **Public images.** The images on GHCR under `k8s/` are public, as the repo is.
- **Not on AWS.** The EKS unit and overlay haven't run, as nothing is deployed.

## Status

Accepted. Proved in CI on kind; EKS is implemented, not deployed.
