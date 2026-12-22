#!/usr/bin/env bash
# Which image each Lambda and AgentCore unit deploys (decision 95), for the aws workflow's plan job.
# With a commit: the image the images workflow built from it, which must pass the release check. Without one (an
# infrastructure change, or deploy-aws.sh): the newest image that passes it, newest first, so an image built from
# a branch, which can't pass, is skipped with a warning rather than blocking every deploy. Either way nothing
# unchecked deploys: with no image that passes, the plan stops.
# Prints one line for $GITHUB_ENV: TF_VAR_image_digests={"app":"sha256:..."}. Logs go to stderr. Also writes
# release-checked.json (each image and its commit), which the apply job checks again before it applies.
# Usage: bash scripts/release-digests.sh <unit> [commit]   (env: PROJECT_NAME, ACTION, AWS credentials, GH_TOKEN)
set -euo pipefail

command -v jq > /dev/null || { echo "::error::release-digests.sh needs jq" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
verify=${VERIFY:-$here/verify-release.sh}
unit=${1:?unit}
commit=${2:-}
case "$unit" in
  functions) apps=(api context copilot) ;;
  agent) apps=(agent) ;;
  *) exit 0 ;;
esac
[ -z "$commit" ] || [[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::Not a full commit SHA: $commit" >&2; exit 1; }

# A destroy deploys nothing, so it needs no image; the variable still has to be set.
if [ "${ACTION:-apply}" = destroy ]; then
  zero="sha256:$(printf '0%.0s' {1..64})"
  printf 'TF_VAR_image_digests=%s\n' "$(printf '%s\n' "${apps[@]}" | jq -R . | jq -sc --arg d "$zero" 'map({(.): $d}) | add')"
  echo '[]' > release-checked.json
  exit 0
fi

: "${PROJECT_NAME:?PROJECT_NAME}"
registry="$(aws sts get-caller-identity --query Account --output text).dkr.ecr.${AWS_REGION:-ap-southeast-2}.amazonaws.com"
aws ecr get-login-password | docker login --username AWS --password-stdin "$registry" > /dev/null

digests='{}'
checked='[]'
for app in "${apps[@]}"; do
  repo="$PROJECT_NAME/$app"
  # Each image tagged with the commit it was built from, newest first; only the named commit's, if one is named.
  if ! images=$(aws ecr describe-images --repository-name "$repo" --filter tagStatus=TAGGED --output json 2>&1); then
    echo "::error::Couldn't list $repo: $images" >&2
    exit 1
  fi
  candidates=$(jq -r --arg c "$commit" '[.imageDetails[] | . as $i | ($i.imageTags // [])[]
      | select(test("^[0-9a-f]{40}$")) | select($c == "" or . == $c)
      | {d: $i.imageDigest, t: ., at: $i.imagePushedAt}] | sort_by(.at) | reverse | .[] | "\(.d) \(.t)"' <<< "$images")
  [ -n "$candidates" ] || { echo "::error::No image in $repo${commit:+ built from $commit}: run the images workflow first." >&2; exit 1; }
  found=
  while read -r digest tag; do
    echo "$repo: $digest, built from $tag" >&2
    if bash "$verify" "$registry/$repo@$digest" "$tag" refs/heads/main >&2; then
      found=$digest
      break
    fi
    echo "::warning::$repo@$digest failed the release check, so it can't deploy (decision 95)." >&2
  done <<< "$candidates"
  [ -n "$found" ] || { echo "::error::No image in $repo passes the release check, so nothing is deployed." >&2; exit 1; }
  digests=$(jq -c --arg a "$app" --arg d "$found" '. + {($a): $d}' <<< "$digests")
  checked=$(jq -c --arg i "$registry/$repo@$found" --arg c "$tag" '. + [{image: $i, commit: $c}]' <<< "$checked")
done
echo "$checked" > release-checked.json
printf 'TF_VAR_image_digests=%s\n' "$digests"
