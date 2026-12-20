# 0082. Standalone flag

- Area: Flags
- Date: 2026-12-20

## Context

The app should deploy where there's no landing zone, such as a personal account.

## Decision

One flag builds the landing zone's pieces when none is present. Off uses the vended ones.

## Why

The demo runs without the landing zone, and the design stays the one an insurer uses.

## Consequences

Both paths have to validate on every change.

## Status

Accepted. Not built yet: [#169](https://github.com/euginevd/travel-claims/issues/169)
