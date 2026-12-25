# 0082. Standalone flag

**Status:** Superseded by [0117](../0117-landing-zone.md), 25 December 2026. Accepted 20 December 2026. Built as code; nothing is deployed

## Context

The app should deploy where there's no landing zone, such as a personal account.

## Decision

One flag builds the landing zone's pieces when none is present. Off uses the vended ones.

## Rationale

The demo runs without the landing zone, and the design stays the one an insurer uses.

## Implications

Both paths have to validate on every change.
