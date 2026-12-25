# 0112. Design

**Status:** Accepted, 25 December 2026

Replaces [0021](archive/0021-canopy-design-system.md), [0057](archive/0057-dashboard-leads-with-the-agent.md), [0065](archive/0065-pages-fit-the-window.md), [0084](archive/0084-logo.md) and [0085](archive/0085-icons.md).

## Context

The apps are shown to clients and employers, and the first look read as generic. Handlers need to see quickly what the agent did and what it needs from them.

## Risks

The apps look generated, or a handler misses the claim that needs them.

## Decision

- **Look:** the Canopy design system, with white pages, Newsreader headlines and a coral accent. Staff apps use a denser version.
- **Logo:** a three-scallop umbrella on a coral tile.
- **Icons:** Lucide only. No emoji, sparkles or stock images.
- **Fit:** dashboard and console pages fit 1710×1270 without scrolling. Long lists scroll inside their panel.
- **Handlers' home page:** Today, with the claims that need them and why. A claim opens on the agent's verdict and the one action it needs.
- **At the start:** the agent is off until a senior handler turns it on.

## Rationale

- One thing at a time suits handlers as much as customers.
- Starting with the agent off lets people watch it work.

## Alternatives

- **Fit a 1440×900 laptop too:** content would have to go.

## Implications

- Smaller screens scroll the page.
- While the agent is off, every claim goes to people.

## Review

Look at this again if handlers work on smaller screens.

The rules are in the [design system](../design-system.md).
