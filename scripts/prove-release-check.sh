#!/usr/bin/env bash
# Proves the release check (verify-release.sh) both ways, for the supply-chain workflow (decision 95): the image
# sign.yml signed passes, and six that mustn't deploy are denied. The signature step denies those first, so the
# attestation half is proved on its own too: the signed image's build record passes with the check's own flags,
# and fails with the wrong commit, branch, signer or type. Writes evidence.json with the tool versions and each
# case's expected and actual result, and fails if any case comes out wrong.
# Usage: bash scripts/prove-release-check.sh <signed name@digest> <unsigned name@digest> <other name@digest> <commit> <ref>
#   signed:   built and signed by sign.yml in this run
#   unsigned: pushed and never signed
#   other:    signed here, by this workflow's own identity rather than sign.yml's
set -uo pipefail

command -v jq > /dev/null || { echo "::error::prove-release-check.sh needs jq"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
signed=${1:?signed} unsigned=${2:?unsigned} other=${3:?other} commit=${4:?commit} ref=${5:?ref}
zeros=$(printf '0%.0s' {1..40})

# The "other" image gets a real keyless signature, just not from the workflow the check trusts.
cosign sign --yes "$other" > /dev/null 2>&1 || { echo "::error::Couldn't sign $other for the wrong-signer case"; exit 1; }

# A revoked list naming the signed image, for the revoked case only.
revoked_list=$(mktemp)
trap 'rm -f "$revoked_list"' EXIT
echo "${signed##*@} signed in a window when the signer may have been compromised" > "$revoked_list"

cases=()
add() { cases+=("$1|$2|$3|$4|$5|${6:-}"); }  # name | expected | image | commit | ref | revoked list
add "Signed by sign.yml on this ref, with its build record and SBOM" allow "$signed" "$commit" "$ref"
add "Never signed" deny "$unsigned" "$commit" "$ref"
add "Signed by another workflow" deny "$other" "$commit" "$ref"
add "Named by tag, not digest" deny "${signed%@*}:$commit" "$commit" "$ref"
add "Signed at a different commit" deny "$signed" "$zeros" "$ref"
add "Signed on a different branch" deny "$signed" "$commit" refs/heads/not-main
add "Signed properly, then revoked" deny "$signed" "$commit" "$ref" "$revoked_list"

repo=${GITHUB_REPOSITORY:?GITHUB_REPOSITORY}
signer="$repo/.github/workflows/sign.yml"
provenance=https://slsa.dev/provenance/v1
attest=()
add_attest() { attest+=("$1|$2|$3|$4|$5|$6"); }  # name | expected | commit | ref | signer | predicate type
add_attest "Build record: the check's own flags" allow "$commit" "$ref" "$signer" "$provenance"
add_attest "SBOM: the check's own flags" allow "$commit" "$ref" "$signer" https://cyclonedx.org/bom
add_attest "Build record: a different commit" deny "$zeros" "$ref" "$signer" "$provenance"
add_attest "Build record: a different branch" deny "$commit" refs/heads/not-main "$signer" "$provenance"
add_attest "Build record: a different signer workflow" deny "$commit" "$ref" "$repo/.github/workflows/supply-chain.yml" "$provenance"
add_attest "An attestation type sign.yml never makes" deny "$commit" "$ref" "$signer" https://spdx.dev/Document

results='[]'
wrong=0
record() {  # name expected actual image output
  [ "$3" = "$2" ] || wrong=$((wrong + 1))
  echo "$([ "$3" = "$2" ] && echo ok || echo WRONG)  $1: expected $2, got $3"
  results=$(jq -c --arg n "$1" --arg e "$2" --arg a "$3" --arg i "$4" --arg o "$(tail -n 2 <<< "$5")" \
    '. + [{case: $n, image: $i, expected: $e, actual: $a, output: $o}]' <<< "$results")
}
for c in "${cases[@]}"; do
  IFS='|' read -r name expected image at on list <<< "$c"
  # Every case but the revoked one reads an empty list, so the repo's own can't change the result.
  if output=$(REVOKED_FILE="${list:-/dev/null}" bash "$here/verify-release.sh" "$image" "$at" "$on" 2>&1); then actual=allow; else actual=deny; fi
  record "$name" "$expected" "$actual" "$image" "$output"
done
for c in "${attest[@]}"; do
  IFS='|' read -r name expected at on by type <<< "$c"
  if output=$(gh attestation verify "oci://$signed" -R "$repo" --signer-workflow "$by" --source-ref "$on" \
    --source-digest "$at" --cert-oidc-issuer https://token.actions.githubusercontent.com --deny-self-hosted-runners \
    --predicate-type "$type" 2>&1); then actual=allow; else actual=deny; fi
  record "$name" "$expected" "$actual" "$signed" "$output"
done

jq -n --argjson results "$results" --arg commit "$commit" --arg ref "$ref" --arg run "${GITHUB_SERVER_URL:-}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}" \
  --arg at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg cosign "$(cosign version 2>&1 | sed -n 's/^GitVersion: *//p')" \
  --arg gh "$(gh --version | head -1)" --argjson wrong "$wrong" \
  '{ran_at: $at, run: $run, commit: $commit, ref: $ref, tools: {cosign: $cosign, gh: $gh}, passed: ($wrong == 0), results: $results}' \
  > evidence.json

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    echo "## Release check, proved both ways"
    echo
    echo "| Case | Expected | Actual |"
    echo "| --- | --- | --- |"
    jq -r '.results[] | "| \(.case) | \(.expected) | \(.actual) |"' evidence.json
  } >> "$GITHUB_STEP_SUMMARY"
fi
[ "$wrong" -eq 0 ] || { echo "::error::$wrong case(s) came out wrong: the release check can't be trusted."; exit 1; }
echo "All $((${#cases[@]} + ${#attest[@]})) cases came out as expected."
