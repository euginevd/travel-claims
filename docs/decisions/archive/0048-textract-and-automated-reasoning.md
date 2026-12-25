# 0048. Receipts read by Textract, answers checked by Automated Reasoning

**Status:** Superseded by [0114](../0114-models-and-receipts.md), 25 December 2026. Accepted 12 November 2026.

## Context

A customer makes the receipt image, and it can hide text that a person misses and a model reads.

## Decision

Textract's `AnalyzeExpense` turns each receipt into text before any model sees it, falling back to the image marked unread; an Automated Reasoning policy from the wording checks Ask UnderCover's answers and holds back any it contradicts. Both stay in Sydney; neither runs locally.

## Rationale

No model reads an image a customer made, and answers must follow the wording.

Instead of: grounding alone.

## Implications

Each page costs about a cent to read. Neither service runs locally.
