#!/usr/bin/env bash
# The release check (decision 95). An image may deploy only if, for its digest:
#   1. cosign finds a keyless signature made by this repo's sign workflow (.github/workflows/sign.yml), on the
#      expected ref, in a run at the expected commit, with GitHub's token as the issuer;
#   2. GitHub holds a SLSA build provenance attestation from that workflow, for that ref and commit, made on
#      GitHub's hosted runners;
#   3. and a CycloneDX SBOM attestation from the same;
#   4. and its digest isn't revoked in .github/revoked-digests.txt (one digest per line, then a reason).
# Anything missing or different denies. A tag is refused: only a digest names one image for good.
# Revoking is how an image signed in a compromised window stops deploying: its signature would still pass.
# Needs cosign and gh on PATH, a registry login, and GH_TOKEN for GitHub's attestations.
# Usage: bash scripts/verify-release.sh <registry/name@sha256:digest> <commit> [ref, default refs/heads/main]
# REPO=<owner/name> sets the repo (default: GITHUB_REPOSITORY, else this clone's); REVOKED_FILE, the revoked list.
# Exit: 0 allow, 1 deny, 2 usage.
set -uo pipefail

image=${1:-}
commit=${2:-}
ref=${3:-refs/heads/main}
repo=${REPO:-${GITHUB_REPOSITORY:-$(gh repo view --json nameWithOwner --jq .nameWithOwner 2>/dev/null)}}
issuer=https://token.actions.githubusercontent.com
signer=".github/workflows/sign.yml"
revoked=${REVOKED_FILE:-$(cd "$(dirname "$0")/.." && pwd)/.github/revoked-digests.txt}

usage() { echo "Usage: verify-release.sh <registry/name@sha256:digest> <commit> [ref]" >&2; exit 2; }
[ -n "$image" ] && [ -n "$commit" ] && [ -n "$repo" ] || usage
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "Not a full commit SHA: $commit" >&2; usage; }
[[ "$ref" =~ ^refs/(heads|tags|pull)/.+ ]] || { echo "Not a git ref: $ref" >&2; usage; }

deny() { echo "DENY  $image: $1"; exit 1; }
# The last lines of a tool's own error, so a denial says why.
why() { tail -n 3 "$1" | tr '\n' ' ' | cut -c1-300; }

[[ "$image" =~ ^[^@[:space:]]+@sha256:[0-9a-f]{64}$ ]] || deny "not pinned by digest (a tag can be moved to another image)"
digest=${image##*@}
if [ -f "$revoked" ] && grep -q "^$digest\b" "$revoked"; then
  deny "revoked: $(grep -m1 "^$digest" "$revoked" | cut -d' ' -f2- | cut -c1-200)"
fi

out=$(mktemp)
trap 'rm -f "$out"' EXIT

if ! cosign verify "$image" \
  --certificate-identity "https://github.com/$repo/$signer@$ref" \
  --certificate-oidc-issuer "$issuer" \
  --certificate-github-workflow-repository "$repo" \
  --certificate-github-workflow-sha "$commit" > /dev/null 2> "$out"; then
  deny "no signature from $signer on $ref at ${commit:0:12} ($(why "$out"))"
fi
echo "PASS  signature: $signer on $ref at ${commit:0:12}"

for type in https://slsa.dev/provenance/v1 https://cyclonedx.org/bom; do
  if ! gh attestation verify "oci://$image" -R "$repo" \
    --signer-workflow "$repo/$signer" \
    --source-ref "$ref" --source-digest "$commit" \
    --cert-oidc-issuer "$issuer" --deny-self-hosted-runners \
    --predicate-type "$type" > /dev/null 2> "$out"; then
    deny "no $type attestation from $signer on $ref at ${commit:0:12} ($(why "$out"))"
  fi
  echo "PASS  attestation: $type"
done
echo "ALLOW $image"
