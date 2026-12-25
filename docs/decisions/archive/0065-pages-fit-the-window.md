# 0065. Pages fit the window

**Status:** Superseded by [0112](../0112-design.md), 25 December 2026. Accepted 14 November 2026.

## Context

Staff work on large screens, and pages ran past the bottom or left a third empty.

## Decision

Dashboard and console pages fit 1710×1270 without scrolling: the last row fills what's left and its list scrolls inside, and detail sections sit behind pill tabs ([design system](../../design-system.md) 40).

## Rationale

The developer works on that screen, and pages either ran far past it or left a third empty.

Instead of: fitting a 1440×900 laptop too, which would have meant cutting content.

## Implications

Lists scroll inside their panel. Smaller screens scroll the page.
