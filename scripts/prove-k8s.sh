#!/usr/bin/env bash
# Proves the cluster's rules both ways, for the kubernetes workflow (decision 97), once Argo CD has the app running.
# Each pod case asks the API server to admit a pod (a server-side dry run: every admission check runs, nothing
# starts) that breaks one rule and keeps the rest, as break-glass, so only the rule under test can refuse it; a
# refusal must name that rule. Then a cluster admin's hand change is refused, and a break-glass change is undone by
# Argo CD. Writes k8s-evidence.json and fails if any case comes out wrong.
# Usage: bash scripts/prove-k8s.sh <signed name@digest> <unsigned name@digest> <other name@digest>
#   signed:   one of the app's images, as released
#   unsigned: pushed and never signed
#   other:    signed by this workflow's own identity rather than sign.yml's
#        bash scripts/prove-k8s.sh --ready <unsigned name@digest>
#   waits until Kyverno refuses the unsigned image, as it takes a moment to start enforcing a new policy
set -uo pipefail

command -v jq > /dev/null || { echo "::error::prove-k8s.sh needs jq"; exit 1; }
ns=undercover
glass=(--as=ci-break-glass --as-group=undercover:break-glass --as-group=system:authenticated)
foreign="docker.io/library/busybox@sha256:$(printf '0%.0s' {1..64})"

pod() {  # image, run-as user, read-only root
  cat << EOF
apiVersion: v1
kind: Pod
metadata:
  name: admission-case
  namespace: $ns
spec:
  automountServiceAccountToken: false
  securityContext:
    runAsNonRoot: $([ "$2" = 0 ] && echo false || echo true)
    runAsUser: $2
    seccompProfile: { type: RuntimeDefault }
  containers:
    - name: case
      image: $1
      resources:
        requests: { cpu: 10m, memory: 16Mi }
        limits: { memory: 32Mi }
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: $3
        capabilities: { drop: [ALL] }
EOF
}

if [ "${1:-}" = --ready ]; then
  unsigned=${2:?unsigned}
  for _ in $(seq 1 30); do
    output=$(pod "$unsigned" 10001 true | kubectl create --dry-run=server -f - "${glass[@]}" 2>&1)
    if grep -q "sign.yml signed" <<< "$output"; then echo "Kyverno refuses unsigned images."; exit 0; fi
    echo "Not yet: $output"
    sleep 10
  done
  echo "::error::Kyverno never started refusing unsigned images"; exit 1
fi
signed=${1:?signed} unsigned=${2:?unsigned} other=${3:?other}

results='[]'
wrong=0
record() {  # name expected actual output
  [ "$3" = "$2" ] || wrong=$((wrong + 1))
  echo "$([ "$3" = "$2" ] && echo ok || echo WRONG)  $1: expected $2, got $3"
  [ "$3" = "$2" ] || echo "    $4"
  results=$(jq -c --arg n "$1" --arg e "$2" --arg a "$3" --arg o "$(head -c 600 <<< "$4")" \
    '. + [{case: $n, expected: $e, actual: $a, output: $o}]' <<< "$results")
}

# A refusal counts only if it names the rule (the word given), so a pod refused for something else fails the case.
admit() {  # name expected word image user read-only
  local output actual
  if output=$(pod "$4" "$5" "$6" | kubectl create --dry-run=server -f - "${glass[@]}" 2>&1); then
    actual=allow
  elif grep -qi -- "$3" <<< "$output"; then
    actual=deny
  else
    actual="deny, for another reason"
  fi
  record "$1" "$2" "$actual" "$output"
}
admit "Signed by sign.yml, by digest, hardened" allow - "$signed" 10001 true
admit "Never signed" deny "sign.yml signed" "$unsigned" 10001 true
admit "Signed by another workflow" deny "sign.yml signed" "$other" 10001 true
admit "Named by tag, not digest" deny "digest" "${signed%@*}:latest" 10001 true
admit "From another registry" deny "Images come only from" "$foreign" 10001 true
admit "Runs as root" deny "PodSecurity" "$signed" 0 true
admit "Writable root filesystem" deny "read-only root" "$signed" 10001 false

# A cluster admin (this job's own kubeconfig) changing things by hand: refused, each by the rule that guards it.
direct() {  # name word command...
  local name=$1 word=$2 output actual
  shift 2
  if output=$("$@" --dry-run=server 2>&1); then actual=allow
  elif grep -q -- "$word" <<< "$output"; then actual=deny
  else actual="deny, for another reason"; fi
  record "$name" deny "$actual" "$output"
}
git="changes only through Git"
direct "A cluster admin scales a deployment" "$git" kubectl -n "$ns" scale deployment/home --replicas=2
# A different image, or kubectl sends nothing; only the gitops-only rule looks at a Deployment, so it's the one tested.
direct "A cluster admin swaps an image" "$git" kubectl -n "$ns" set image deployment/home "home=$unsigned"
direct "A cluster admin edits a setting" "$git" kubectl -n "$ns" patch configmap undercover --type merge -p '{"data":{"LOCAL_SIGN_IN":"false"}}'
direct "A cluster admin runs a job" "$git" kubectl -n "$ns" create job by-hand --image "$signed"
direct "Argo CD pointed at an unmerged branch" "never a branch" \
  kubectl -n argocd patch application undercover --type merge -p '{"spec":{"source":{"targetRevision":"some-branch"}}}'
direct "Argo CD given a patch of its own" "no patches of their own" \
  kubectl -n argocd patch application undercover --type merge -p '{"spec":{"source":{"kustomize":{"namePrefix":"x-"}}}}'
direct "The policies moved, to prune them" "own project and folder" \
  kubectl -n argocd patch application undercover-policies --type merge -p '{"spec":{"source":{"path":"deploy/k8s/kind/app"}}}'

# Break-glass may change it, and Argo CD puts Git's version back (self-heal).
want=$(kubectl -n "$ns" get deployment/home -o jsonpath='{.spec.replicas}')
if output=$(kubectl -n "$ns" scale deployment/home --replicas=$((want + 1)) "${glass[@]}" 2>&1); then
  actual="not undone"
  for _ in $(seq 1 36); do
    sleep 5
    if [ "$(kubectl -n "$ns" get deployment/home -o jsonpath='{.spec.replicas}')" = "$want" ]; then actual=undone; break; fi
  done
else
  actual="refused"
fi
record "Break-glass scales a deployment, and Argo CD undoes it" undone "$actual" "$output"

jq -n --argjson cases "$results" --arg kubernetes "$(kubectl version -o json | jq -r .serverVersion.gitVersion)" \
  --arg revision "$(kubectl -n argocd get application undercover -o jsonpath='{.status.sync.revision}')" \
  --argjson images "$(kubectl -n argocd get application undercover -o json | jq -c '.spec.source.kustomize.images')" \
  '{kubernetes: $kubernetes, synced_revision: $revision, released_images: $images, cases: $cases}' > k8s-evidence.json

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    echo "### The cluster's rules, both ways"
    echo
    echo "| Case | Expected | Result |"
    echo "|---|---|---|"
    jq -r '.[] | "| \(.case) | \(.expected) | \(.actual) |"' <<< "$results"
  } >> "$GITHUB_STEP_SUMMARY"
fi

[ "$wrong" -eq 0 ] || { echo "::error::$wrong case(s) came out wrong"; exit 1; }
echo "Every case came out as expected."
