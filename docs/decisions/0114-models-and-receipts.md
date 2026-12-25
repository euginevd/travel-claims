# 0114. Models and receipts

**Status:** Accepted, 25 December 2026

Replaces [0048](archive/0048-textract-and-automated-reasoning.md), [0050](archive/0050-data-automation-option.md), [0078](archive/0078-australian-inference-profile.md) and [0100](archive/0100-own-model-profiles.md).

## Context

Real claim data has to stay in Australia. A customer makes the receipt image, which can hide text that a person misses and a model reads.

## Risks

Claim data leaves Australia, or hidden text in a receipt steers the agent.

## Decision

On AWS, Claude runs on Amazon Bedrock's Australian profile. The Anthropic API is only for local work with made-up data.

- **Profiles:** the app makes its own for Sonnet, Haiku and Opus, so the bill shows what it spent.
- **Receipts:** Amazon Textract turns each one into text before any model sees it. If it can't, the image is marked unread.
- **Answers about cover:** an Automated Reasoning check holds back any that contradict the policy wording.

## Rationale

- Shared profiles can't show which app spent what.
- An answer about cover has to follow the wording.

## Alternatives

- **Bedrock Data Automation for receipts:** it reads more kinds of document, but may process them outside Australia. It's there as a setting, and off.

## Implications

- No AWS setting may allow the Anthropic API.
- Fable isn't on the landing zone's approved list, so it can't be compared there.
- Each receipt page costs about a cent, and neither check runs locally.
- The profiles have to be made before the parts that call them.

## Review

Look at this again if Data Automation keeps data in Australia, or a needed model isn't offered here.

Where data goes is in [Data](../spec/data.md).
