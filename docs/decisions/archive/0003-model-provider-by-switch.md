# 0003. Anthropic API locally, Claude on AWS by switch

**Status:** Superseded by [0078](../0078-australian-inference-profile.md). Decided 8 November 2026

## Context

The app had to run on a laptop before any AWS account was set up.

## Decision

One module per app picks the provider; decision 15 sets AWS's.

## Rationale

An API key is quickest to test; Bedrock in Sydney keeps real data in Australia (spec 26).

Instead of: OpenRouter.

## Implications

Each app has one module that calls Claude, so a provider change touches one file.
