# 0103. An exception to "buy before build": the agents are built in-house

- **Number:** 0103
- **Owner:** Head of claims operations
- **Status:** Draft
- **Signed by:** Nobody yet. The architecture review board's chair signs it
- **Good until:** 23 December 2027 (*proposed*), the group's 12-month limit for an exception

- Area: Agents
- Date: 2026-12-23

## Context

travel-claims follows the group's eight principles, with one exception. The group's principle "buy before build" (PRI-003, in reef-architecture) says to build only what sets the company apart or keeps control of Restricted data. A project compares a bought product first and records why it was picked or not.

The claim agents in this repo are built in-house. No record has said so until now.

Only the architecture review board can allow an exception to a principle, and only with an end date within 12 months.

## Decision

The agents are built in-house, as an exception to "buy before build". This covers the claim agent, its guardian and the tools it calls.

The policy system stays as it is. Nothing else in travel-claims is covered by this exception.

- **Compared with:** Five Sigma Clive and Shift Claims, in a [desk comparison](../buy-before-build.md) of their public pages, read on 24 December 2026. Neither fits. Clive comes close: it lists Australian hosting, but in the vendor's cloud, and its page doesn't state payment limits.

## Why

- **Restricted data stays under our control.** Claims hold Restricted data. Built in-house, the agents run in our own accounts, and no vendor holds the data.
- **Payments stay out of the model's reach.** The agent decides, and code pays, once at most ([decision 4](0004-agent-decides-code-pays.md)). A guardian checks each action in code ([decision 61](0061-guardian-in-code.md)). Clive automates payment workflows and Shift's agents prepare payments, and neither page says what limits apply.

## Consequences

- This record is a draft, and a draft approves nothing. It needs the review board's chair's signature.
- Before 23 December 2027, the owner either renews it at the review board or ends it.
- It ends early if a bought product keeps Restricted data under our control and keeps payments out of the model's reach. Then we compare it, record the result, and replace this record.

## Status

Draft. Not signed by the architecture review board.
