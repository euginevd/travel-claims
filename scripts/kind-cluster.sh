#!/usr/bin/env bash
# Makes the CI cluster (decision 97): kind from deploy/k8s/kind/cluster.yaml, then the platform on it (Kyverno and
# Argo CD, pinned: cluster-platform.sh). Needs kind, kubectl, curl and jq. Usage: bash scripts/kind-cluster.sh
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
kind create cluster --config "$here/../deploy/k8s/kind/cluster.yaml" --wait 3m
echo "kind $(kind version | awk '{print $2}')"
bash "$here/cluster-platform.sh"
