# 0020. Senior handlers dispatch the live queue

**Status:** Accepted, 10 November 2026

## Context

Starting the agent on the whole queue decides many claims at once.

## Decision

Only a senior handler can set the agent working through the live queue.

## Rationale

A dispatch decides claims in bulk, so it sits with whoever holds the kill switch; it reuses `start_claim`'s compare-and-set (R25).

Instead of: any handler, or a job queue.

## Implications

The agent switch (decision 57) later took over from Dispatch, with the same owner.
