# 0078. Claude through Bedrock's Australian inference profile

- Area: Build
- Date: 2026-12-20

## Context

Decisions 3 and 15 let AWS call the Anthropic API, which is outside Australia.

## Decision

On AWS, Claude runs on Bedrock through the Australian inference profile. The Anthropic API is for local work with synthetic data.

## Why

Real claim data stays in Australia.

## Consequences

No AWS setting may allow the Anthropic API. It supersedes decisions 3 and 15.

## Status

Accepted. Not built yet: [#170](https://github.com/euginevd/travel-claims/issues/170)
