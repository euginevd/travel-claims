# 0102. The alerts reuse the audit chain check for five minutes

**Status:** Superseded by [0120](../0120-audit-log.md), 25 December 2026. Accepted 23 December 2026.

## Context

The alert bell polls `/alerts` every 30 seconds in every open console. Each poll sealed and checked the whole audit chain (decision 60), and read the whole audit log twice to do it: once to seal, once to compare. The log only grows, so every console tab cost two full reads a minute, forever.

## Decision

- A chain check reads the log once for sealing and comparing. It reads again only to confirm that an entry is missing, as before.
- The alerts reuse the last check in the same process if it's under five minutes old (`CHAIN_KEPT_FOR`). Otherwise they check afresh.
- The Audit page (`/audit/chain`) always checks afresh, and its result is what the alerts then show.

## Rationale

The bell needs to show a broken chain, not to prove the chain on every poll. Five minutes is short next to how fast anyone acts on that alert, and the Audit page stays the place to check it now. A timer job would read the log just as often with no one watching.

## Implications

- Polling the alerts reads the whole log at most once every five minutes per process, not twice every 30 seconds per tab.
- A record changed after sealing can take up to five minutes to show on the bell. It shows at once on the Audit page. A broken chain stays broken: every fresh check finds it again.
- New entries get sealed up to five minutes later when nobody opens the Audit page. A record changed in that window, before its first seal, isn't caught, which is the same limit decision 60 already names, over a slightly longer window.
