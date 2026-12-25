# 0006. Containers on EKS

**Status:** Superseded by [0037](../0037-one-enterprise-design.md). Decided 8 November 2026

## Context

The same images were meant to run on a laptop and on AWS.

## Decision

Run the app's containers on Amazon EKS.

## Rationale

EKS inherits an enterprise platform's controls: GitOps, admission control and network policy.

## Implications

The images stayed; the cluster was never built.
