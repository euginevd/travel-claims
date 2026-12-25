# 0078. Claude through Bedrock's Australian inference profile

**Status:** Superseded by [0114](../0114-models-and-receipts.md), 25 December 2026. Accepted 20 December 2026. Built as code; nothing is deployed

## Context

Decisions 3 and 15 let AWS call the Anthropic API, which is outside Australia.

## Decision

On AWS, Claude runs on Bedrock through the Australian inference profile. The Anthropic API is for local work with synthetic data.

## Rationale

Real claim data stays in Australia.

## Implications

No AWS setting may allow the Anthropic API. It supersedes decisions 3 and 15.
