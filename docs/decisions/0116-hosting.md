# 0116. Hosting

**Status:** Accepted, 25 December 2026

Replaces [0002](archive/0002-local-first.md), [0009](archive/0009-python-3-14.md), [0030](archive/0030-aws-native-serverless.md), [0037](archive/0037-one-enterprise-design.md), [0077](archive/0077-code-and-frameworks.md), [0097](archive/0097-kubernetes-gitops.md) and [0104](archive/0104-three-containers-on-a-laptop.md).

## Context

The app sits idle between uses, and idle servers cost money. It also has to show the pattern most platform teams run, which is Kubernetes deployed from Git.

## Risks

The design costs money while nobody uses it, or works on a laptop and not in the cloud.

## Decision

Prove the app locally with Docker, then deploy one design to AWS.

- **On AWS:** Lambda, AgentCore Runtime and Aurora DSQL, with almost nothing billed while idle.
- **On a laptop:** three containers: `web`, `app` and `db`.
- **On Kubernetes:** a second way to run it, deployed by Argo CD from Git. The cluster admits only signed images. It's proved on a temporary cluster in every test run, and the AWS one is *not deployed*.
- **Code:** Python 3.14, LangGraph, FastAPI and React with Vite.

## Rationale

- Most faults show up on a laptop, before they cost anything.
- Git is the only way into the cluster, so what runs is what was reviewed.
- None of the frameworks ties the app to one model provider.

## Alternatives

- **Several tiers of the design:** made one app look like several.
- **A cluster that's always on:** costs money even when idle.

## Implications

- The first call after a quiet spell is slow.
- On a laptop, four services share the `app` container. Each still has its own user and settings.
- The cluster rules stop mistakes, not a determined administrator.
- Python 3.15 waits on one package.

## Review

Look at this again when the app is deployed to AWS, or has steady traffic.

The parts are in [Platform](../spec/platform.md).
