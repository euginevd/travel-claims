# 0032. A wide bootstrap while building, for a prototype only

**Status:** Superseded by [0090](../0090-narrow-deploy-role.md). Decided 11 November 2026

## Context

The AWS services in use were still changing every day.

## Decision

It grants Bedrock, AgentCore, AWS's AI and workflow services, limited to `ap-southeast-2` or `travel-claims-*`, with commitments denied; a permissions audit narrows it once built.

## Rationale

New AI features shouldn't wait on a bootstrap change.

Instead of: least privilege from the start, which production keeps.

## Implications

The deploy role could do far more than the Terraform needed.
