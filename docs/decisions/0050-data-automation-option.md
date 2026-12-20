# 0050. Bedrock Data Automation as an option

- Area: Flags
- Date: 2026-11-12

## Context

Bedrock Data Automation reads documents Textract can't.

## Decision

`RECEIPT_READER` picks `textract` (the default), `data-automation` or `none`. Data Automation stays off until it runs an asynchronous project, since a synchronous one refuses the Receipt blueprint. Its Asia Pacific profile may process outside Australia, so real data keeps Textract.

## Why

Data Automation reads more kinds of document than Textract, but it isn't ready for receipts here and may not keep data in Australia.

Instead of: Data Automation by default.

## Consequences

Real claim data stays with Textract, in Sydney.

## Status

Accepted
