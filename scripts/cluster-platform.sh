#!/usr/bin/env bash
# Puts the platform on the current cluster (decision 97): Kyverno and Argo CD from their release manifests, each
# checked against a pinned SHA-256 before it's applied, and waits until both are ready. The kind cluster in CI
# (kind-cluster.sh) and EKS (infra/aws/kubernetes) run the same versions.
# Bump a version and its sum together (AGENTS.md rule 24: 7 days old): sha256sum of the downloaded install.yaml.
# Needs kubectl (pointed at the cluster), curl and jq. Usage: bash scripts/cluster-platform.sh
set -euo pipefail

kyverno_version=v1.20.0
kyverno_sum=a93cbe980ce77142f6a5b2c0fdee72a2aaa7b1d0434116d2adbed1909dc9483e
argocd_version=v3.6.6
argocd_sum=5c6cc5d6f5ceb096106c593680ef0b99c49e70a0186bc8cd6f8c8ea868025d5e

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# What a namespace's pods are doing, when they don't become ready in time.
state() {  # namespace
  kubectl -n "$1" get pods -o wide || true
  kubectl -n "$1" get events --sort-by=.metadata.creationTimestamp | tail -40 || true
  for pod in $(kubectl -n "$1" get pods -o name | grep -v Running || true); do
    kubectl -n "$1" describe "$pod" | tail -25 || true
    kubectl -n "$1" logs "$pod" --all-containers --tail 30 || true
  done
}

fetch() {  # url sum file
  curl -fsSL --retry 3 -o "$3" "$1"
  echo "$2  $3" | sha256sum -c --quiet - || { echo "::error::$1 doesn't match its pinned SHA-256"; exit 1; }
}

fetch "https://github.com/kyverno/kyverno/releases/download/$kyverno_version/install.yaml" "$kyverno_sum" "$work/kyverno.yaml"
# Server-side: Kyverno's CRDs are too large for the annotation a client-side apply keeps.
kubectl apply --server-side -f "$work/kyverno.yaml" > /dev/null
kubectl -n kyverno wait deployment --all --for=condition=Available --timeout=8m || { state kyverno; exit 1; }

fetch "https://raw.githubusercontent.com/argoproj/argo-cd/$argocd_version/manifests/install.yaml" "$argocd_sum" "$work/argocd.yaml"
kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f - > /dev/null
kubectl -n argocd apply --server-side -f "$work/argocd.yaml" > /dev/null
kubectl -n argocd wait deployment --all --for=condition=Available --timeout=8m || { state argocd; exit 1; }
kubectl -n argocd rollout status statefulset/argocd-application-controller --timeout=5m || { state argocd; exit 1; }

echo "Kubernetes $(kubectl version -o json | jq -r .serverVersion.gitVersion), Kyverno $kyverno_version, Argo CD $argocd_version"
