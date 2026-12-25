# 0092. Every amount in Australian dollars, at one fixed rate

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 20 December 2026.

## Context

UnderCover is an Australian insurer, but claims and costs were in US dollars. Claude and AWS publish their prices in US dollars.

## Decision

Every amount a person sees is in Australian dollars, written `A$1,234.50`. Claim amounts and limits kept their figures and changed currency.

Model prices stay in US dollars in code, as published, and are converted once at a fixed A$1.50 to US$1 (`AUD_PER_USD`). The AWS bootstrap's budget stays in US dollars, as AWS Budgets takes nothing else.

## Rationale

A published price can be checked against the vendor's page. A fixed rate keeps the daily budget and the evaluation's cost scores the same from one day to the next. The rate was close to the market's in December 2026.

## Implications

Costs are estimates, and the bill will differ a little. If the rate moves by more than 10%, change it in the agent, the Copilot and the api; a test checks the three match. Costs recorded in a local database before this change are still US dollars, and the audit log's older seals no longer match its wording: start with a fresh database.
