#!/usr/bin/env bash
# Installs kind for a workflow job: a pinned release, checked against its published SHA-256, onto the job's PATH.
# A download rather than helm/kind-action, which protect-main.sh's list of allowed actions doesn't include.
# Bump the version and the sum together, from the release's kind-linux-amd64.sha256sum (AGENTS.md rule 24: 7 days
# old), and the node image in deploy/k8s/kind/cluster.yaml from the same release's notes.
set -euo pipefail

version=v0.33.0
case "$(uname -m)" in
  x86_64) arch=amd64; sum=aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d ;;
  *) echo "::error::No pinned kind for $(uname -m)"; exit 1 ;;
esac

bin="${RUNNER_TEMP:-/tmp}/kind-bin"
mkdir -p "$bin"
curl -fsSL --retry 3 -o "$bin/kind" "https://github.com/kubernetes-sigs/kind/releases/download/$version/kind-linux-$arch"
echo "$sum  $bin/kind" | sha256sum -c --quiet - || { echo "::error::kind $version doesn't match its pinned SHA-256"; exit 1; }
chmod +x "$bin/kind"
if [ -n "${GITHUB_PATH:-}" ]; then echo "$bin" >> "$GITHUB_PATH"; fi
echo "kind $version installed in $bin"
