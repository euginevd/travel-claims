#!/usr/bin/env bash
# Installs kind and kubectl for a workflow job: pinned releases, each checked against its published SHA-256, onto
# the job's PATH. A download rather than helm/kind-action, which protect-main.sh's list of allowed actions doesn't
# include. Bump kind and its sum together, from the release's kind-linux-amd64.sha256sum (AGENTS.md rule 24: 7 days
# old), and the node image in deploy/k8s/kind/cluster.yaml from the same release's notes. kubectl matches the node's
# Kubernetes version (the runner's own is newer than the supported skew), its sum from dl.k8s.io's .sha256.
set -euo pipefail

version=v0.33.0
kubectl_version=v1.35.8
case "$(uname -m)" in
  x86_64) arch=amd64; sum=aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d
    kubectl_sum=874d5e72dbb819f43cff16bcd1e4f8bac5b7f2361fe1e55049b0a6c676fb0cbf ;;
  *) echo "::error::No pinned kind for $(uname -m)"; exit 1 ;;
esac

bin="${RUNNER_TEMP:-/tmp}/kind-bin"
mkdir -p "$bin"
curl -fsSL --retry 3 -o "$bin/kind" "https://github.com/kubernetes-sigs/kind/releases/download/$version/kind-linux-$arch"
echo "$sum  $bin/kind" | sha256sum -c --quiet - || { echo "::error::kind $version doesn't match its pinned SHA-256"; exit 1; }
chmod +x "$bin/kind"
curl -fsSL --retry 3 -o "$bin/kubectl" "https://dl.k8s.io/release/$kubectl_version/bin/linux/$arch/kubectl"
echo "$kubectl_sum  $bin/kubectl" | sha256sum -c --quiet - || { echo "::error::kubectl $kubectl_version doesn't match its pinned SHA-256"; exit 1; }
chmod +x "$bin/kubectl"
if [ -n "${GITHUB_PATH:-}" ]; then echo "$bin" >> "$GITHUB_PATH"; fi
echo "kind $version and kubectl $kubectl_version installed in $bin"
