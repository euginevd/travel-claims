# 0050. Bedrock Data Automation as an option

**Status:** Superseded by [0114](../0114-models-and-receipts.md), 25 December 2026. Accepted 12 November 2026.

## Context

Bedrock Data Automation reads documents Textract can't.

## Decision

`RECEIPT_READER` picks `textract` (the default), `data-automation` or `none`. Data Automation stays off until it runs an asynchronous project, since a synchronous one refuses the Receipt blueprint. Its Asia Pacific profile may process outside Australia, so real data keeps Textract.

## Rationale

Data Automation reads more kinds of document than Textract, but it isn't ready for receipts here and may not keep data in Australia.

Instead of: Data Automation by default.

## Implications

Real claim data stays with Textract, in Sydney.
