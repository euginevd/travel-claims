# 0022. A senior handler changes the limits alone, on the record

- Area: Agents
- Date: 2026-11-11

## Context

The approval limit has to change sometimes.

## Decision

The range is fixed in code ($100 to $5,000); each change records who, when, old, new and why (R27).

## Why

A demo needs it in one step; production would add a second approver.

Instead of: a two-person change.

## Consequences

One senior could raise the limit on their own.

## Status

Superseded by [0075](0075-approval-limit-a1000-two-people.md)
