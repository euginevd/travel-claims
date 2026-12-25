# 0075. Approval limit of A$1,000, changed by two people

**Status:** Superseded by [0105](../0105-payments.md), 25 December 2026. Accepted 20 December 2026.

## Context

The limit (decision 7) was in US dollars, and one senior handler could change it alone (decision 22).

## Decision

Code pays alone up to A$1,000. Anything above waits for a senior handler. The range is fixed in code at A$100 to A$5,000. A handler proposes a new limit and a senior handler approves it.

## Rationale

Most claims are small and clear-cut. The range stops a typo becoming a risk, and two people stop one person lifting the limit quietly.

## Implications

A proposed limit changes nothing until it's approved, and the audit log holds both names. The senior handler approves the figure they were shown, and can't approve their own proposal. It supersedes decisions 7 and 22.
