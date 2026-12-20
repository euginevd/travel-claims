# 0048. Receipts read by Textract, answers checked by Automated Reasoning

- Area: Build
- Date: 2026-11-12

## Context

A customer makes the receipt image, and it can hide text that a person misses and a model reads.

## Decision

Textract's `AnalyzeExpense` turns each receipt into text before any model sees it, falling back to the image marked unread; an Automated Reasoning policy from the wording checks Ask UnderCover's answers and holds back any it contradicts. Both stay in Sydney; neither runs locally.

## Why

No model reads an image a customer made, and answers must follow the wording.

Instead of: grounding alone.

## Consequences

Each page costs about a cent to read. Neither service runs locally.

## Status

Accepted
