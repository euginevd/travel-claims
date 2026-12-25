# 0063. Compare picks the claim agent's model; a person and the exam still decide

**Status:** Superseded by [0109](../0109-evaluation.md), 25 December 2026. Accepted 14 November 2026.

## Context

Cheaper models are often good enough, and only a test can say when.

## Decision

Up to three models and efforts run the same practice claims; the page answers with the cheapest that meets the targets, and the judge picks the better of two explanations blind, in both orders. Propose hands a pick to an improvement round, so nothing on the page changes the live agent. Cost guard: Opus and Fable only on 5 claims or 1, each run within the round spending limit, a comparison within three.

## Rationale

The improver tried only the models it thought of, and a 0 to 3 grade can't tell two good explanations apart.

Instead of: letting an engineer switch the model directly.

## Implications

Changing the model takes a comparison, an improvement round and a person's yes.
