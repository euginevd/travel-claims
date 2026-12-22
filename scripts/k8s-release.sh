#!/usr/bin/env bash
# The release step for Kubernetes (decision 97), as release-digests.sh is for Terraform: finds the image each app
# was built as for this commit, runs the release check on it (verify-release.sh: signed by sign.yml for this
# commit and ref, with its build record and SBOM, not revoked), and prints the Argo CD kustomize images that pin
# each app to that digest, as a JSON list. Nothing is printed unless every app passes.
# Usage: bash scripts/k8s-release.sh <registry path> <commit> <ref>
#   registry path: where the apps are, such as ghcr.io/euginevd/travel-claims/k8s, or on EKS the account's
#   <account>.dkr.ecr.ap-southeast-2.amazonaws.com/tcla
# APPS: which apps, space-separated; every app by default. On EKS only the backend runs (deploy/k8s/eks/app):
#   APPS="api context agent copilot".
# Needs docker (logged in to the registry), jq, cosign and gh. VERIFY overrides the check, for tests.
set -euo pipefail

command -v jq > /dev/null || { echo "::error::k8s-release.sh needs jq" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
path=${1:?registry path} commit=${2:?commit} ref=${3:?ref}
verify=${VERIFY:-bash "$here/verify-release.sh"}
known=" api context agent copilot portal dashboard console home "
read -ra apps <<< "${APPS:-$known}"
for app in "${apps[@]}"; do
  [[ "$known" == *" $app "* ]] || { echo "::error::No app called $app" >&2; exit 1; }
done

images='[]'
for app in "${apps[@]}"; do
  name="$path/$app"
  digest=$(docker buildx imagetools inspect "$name:$commit" --format '{{json .Manifest}}' | jq -er .digest) || {
    echo "::error::No $name:$commit to release" >&2; exit 1; }
  # shellcheck disable=SC2086 # VERIFY may be a command with arguments
  if ! $verify "$name@$digest" "$commit" "$ref" >&2; then
    echo "::error::$name@$digest fails the release check: not releasing" >&2; exit 1
  fi
  images=$(jq -c --arg i "undercover/$app=$name@$digest" '. + [$i]' <<< "$images")
done
echo "$images"
