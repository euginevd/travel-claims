# 0101. Advisories with no fix yet: orjson and Pillow

- Area: Security
- Date: 2026-12-23

## Context

Dependabot raised six alerts in December 2026, and none has a fixed release yet. The newest versions on PyPI are the affected ones: orjson 3.13.0 and Pillow 13.0.0.

- **orjson.** There are four advisories:
  - [GHSA-x24x-6cph-g679](https://github.com/advisories/GHSA-x24x-6cph-g679) (critical): the compact serializer writes past its buffer when closing arrays.
  - [GHSA-gxwc-9pfr-x84p](https://github.com/advisories/GHSA-gxwc-9pfr-x84p) (high): a heap overflow in `dumps` on strings followed by numbers.
  - [GHSA-8w9h-qcf8-jg86](https://github.com/advisories/GHSA-8w9h-qcf8-jg86) (high): a hash collision lets `loads` reuse the wrong key.
  - [GHSA-xx49-6mph-j9xm](https://github.com/advisories/GHSA-xx49-6mph-j9xm) (medium): `loads` reads a released memoryview.

  We don't depend on orjson directly. It comes in through `langgraph-checkpoint-postgres` and `langgraph-sdk`, and both require it.
- **Pillow.** One advisory, raised twice: [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) (medium). Integer divide or modulo in `ImageMath` crashes on `INT32_MIN / -1` from a crafted TIFF.

## Decision

We keep both packages until fixes ship, because the code can't reach the vulnerable paths in a way an attacker controls.

- **Pillow.** The api imports only `Image` (`fingerprints.py`, for the receipt fingerprints) and never calls `ImageMath`. Receipts are typed from magic bytes and size-limited (R15). The alerts are dismissed as "vulnerable code not used".
- **orjson.** Three things call it:
  - The agent's memory store (`langgraph.store.postgres`). It calls `loads` on values the agent wrote, under keys our code sets, so a customer can't choose a JSON key. It calls `dumps` only for our own search filters.
  - The LangSmith client. Tracing isn't switched on anywhere, so it never runs.
  - The LangGraph SDK client. We don't use it.

  No path passes a released memoryview. The orjson alerts stay open, so they stay visible until a fix exists.

## Why

Leaving these dependencies would mean replacing LangGraph's Postgres store and checkpointer, a far larger change than the risk on these paths justifies. Dropping Pillow would lose the duplicate-receipt check.

## Consequences

- The weekly uv update brings the fixed orjson and Pillow once released and seven days old (rule 24). A Dependabot security update may come sooner.
- If tracing to LangSmith is ever switched on, or the agent starts writing customer-chosen keys to memory, revisit this decision first.
- Check again when a fix ships, or by 31 March 2027, whichever comes first.

## Status

Accepted.
