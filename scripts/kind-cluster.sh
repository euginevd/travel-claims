#!/usr/bin/env bash
# Makes the CI cluster (decision 97): kind from deploy/k8s/kind/cluster.yaml, then Kyverno and Argo CD from their
# release manifests, each checked against a pinned SHA-256 before it's applied, and waits until both are ready.
# Bump a version and its sum together (AGENTS.md rule 24: 7 days old): sha256sum of the downloaded install.yaml.
# Needs kind, kubectl and curl. Usage: bash scripts/kind-cluster.sh
set -euo pipefail

kyverno_version=v1.20.0
kyverno_sum=a93cbe980ce77142f6a5b2c0fdee72a2aaa7b1d0434116d2adbed1909dc9483e
argocd_version=v3.6.6
argocd_sum=5c6cc5d6f5ceb096106c593680ef0b99c49e70a0186bc8cd6f8c8ea868025d5e

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

fetch() {  # url sum file
  curl -fsSL --retry 3 -o "$3" "$1"
  echo "$2  $3" | sha256sum -c --quiet - || { echo "::error::$1 doesn't match its pinned SHA-256"; exit 1; }
}

kind create cluster --config "$root/deploy/k8s/kind/cluster.yaml" --wait 3m

fetch "https://github.com/kyverno/kyverno/releases/download/$kyverno_version/install.yaml" "$kyverno_sum" "$work/kyverno.yaml"
# Server-side: Kyverno's CRDs are too large for the annotation a client-side apply keeps.
kubectl apply --server-side -f "$work/kyverno.yaml" > /dev/null
kubectl -n kyverno wait deployment --all --for=condition=Available --timeout=5m

fetch "https://raw.githubusercontent.com/argoproj/argo-cd/$argocd_version/manifests/install.yaml" "$argocd_sum" "$work/argocd.yaml"
kubectl create namespace argocd
kubectl -n argocd apply --server-side -f "$work/argocd.yaml" > /dev/null
kubectl -n argocd wait deployment --all --for=condition=Available --timeout=5m
kubectl -n argocd rollout status statefulset/argocd-application-controller --timeout=5m

echo "kind $(kind version | awk '{print $2}'), Kubernetes $(kubectl version -o json | jq -r .serverVersion.gitVersion), Kyverno $kyverno_version, Argo CD $argocd_version"
