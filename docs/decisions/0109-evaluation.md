# 0109. Evaluation

**Status:** Accepted, 25 December 2026

Replaces [0019](archive/0019-judge-is-shown-not-a-gate.md), [0023](archive/0023-success-criteria-in-code.md), [0025](archive/0025-disagreements-feed-the-exam.md), [0026](archive/0026-figures-in-code.md) and [0063](archive/0063-compare-picks-the-model.md).

## Context

Someone has to say whether the agent meets its targets. Cheaper models are often good enough, but only a test can say when.

## Risks

A weak agent looks good because a model marked it, or because it has seen the test.

## Decision

- **Targets:** code works out whether the agent meets them, from its scores and payments.
- **The judge:** a second model grades how well the agent explains itself. Its grades are shown and decide nothing.
- **New cases:** an engineer adds claims where a handler overruled the agent, one at a time. They never go in the held-out set.
- **Choosing a model:** up to three run the same claims, and the page answers with the cheapest that meets the targets. Changing the live one also takes an improvement round and a person's yes.
- **Similar claims:** found by exact rules in code.

## Rationale

- Whether a target is met is a fact, and a model could get it wrong or be steered.
- A held-out set is only fair while it stays unseen.

## Alternatives

- **Let the judge or Copilot decide:** a prompt could move the result.
- **Let an engineer switch the model directly:** skips the test.
- **Find similar claims by meaning:** costs more, and can be steered.

## Implications

- The evaluation set grows with real cases.
- Opus and Fable run on five claims at most, to hold the cost down.

## Review

Look at this again if live results stop matching the test scores.

The targets are in [Assurance](../spec/assurance.md).
