# 0070. Posture covers four frameworks, on the 2026 ids, with no OWASP risk left a gap once the suite has run

**Status:** Superseded by [0110](../0110-red-team.md), 25 December 2026. Accepted 18 November 2026.

## Context

OWASP renumbered its LLM list in 2026 and published two more.

## Decision

Coverage switches between OWASP LLM Top 10 2026, OWASP Agentic Top 10 2026, the OWASP MCP Top 10 (beta) and CSA MAESTRO's layers; each risk's status is worked out in code from the latest run: tested, got through, built in (a build or design control), a gap, or doesn't apply (LLM09: the knowledge base holds no customer data). The attacks, the catalogue and the threat model use the 2026 ids, a moved risk shows its 2025 id, and a run is read by today's suite's tags, so an older report still counts against the right risks. Five attacks (RT-23 to RT-27) test the five that were gaps: memory poisoning, unbounded consumption, inter-agent messages, cascading from one claim to another, and an instruction in what a tool returns.

## Rationale

OWASP renumbered its LLM list in 2026 and published agentic and MCP lists; engineers compare against those, and a gap with no attack says nothing about the control.

Instead of: a per-framework page each, or a coverage score from a vendor's tool. The cascading attack reaches for another claim rather than switching the agent off mid-run, since the switch is shared by the demo's live queue and only a senior handler turns it.

## Implications

The mappings are in [the security spec](../../spec/security.md), and the console shows their live status.
