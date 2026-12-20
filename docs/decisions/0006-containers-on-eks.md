# 0006. Containers on EKS

- Area: Platform
- Date: 2026-11-08

## Context

The same images were meant to run on a laptop and on AWS.

## Decision

Run the app's containers on Amazon EKS.

## Why

EKS inherits an enterprise platform's controls: GitOps, admission control and network policy.

## Consequences

The images stayed; the cluster was never built.

## Status

Superseded by [0037](0037-one-enterprise-design.md)
