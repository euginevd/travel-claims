# 0032. A wide bootstrap while building, for a prototype only

- Area: Platform
- Date: 2026-11-11

## Context

The AWS services in use were still changing every day.

## Decision

It grants Bedrock, AgentCore, AWS's AI and workflow services, limited to `ap-southeast-2` or `travel-claims-*`, with commitments denied; a permissions audit narrows it once built.

## Why

New AI features shouldn't wait on a bootstrap change.

Instead of: least privilege from the start, which production keeps.

## Consequences

The deploy role could do far more than the Terraform needed.

## Status

Superseded by [0090](0090-narrow-deploy-role.md)
