# 0111. AI console

**Status:** Accepted, 25 December 2026

Replaces [0047](archive/0047-security-section.md), [0049](archive/0049-console-leads-with-evals.md), [0058](archive/0058-overview-answers-fit-to-run.md), [0059](archive/0059-ai-control-plane.md), [0067](archive/0067-agent-team-first.md), [0069](archive/0069-daily-budget-cap.md) and [0071](archive/0071-engineers-can-stop.md).

## Context

The console began as a page of test scores. Engineers also need to see what the agents are doing now, and are often the first to notice something wrong.

## Risks

An agent misbehaves or overspends, and the people watching can't stop it.

## Decision

The console has four sections: Observe, Evaluate, Secure and Govern.

- **Home page:** the agents and a live feed of what they're doing, with the evidence that they're fit to run underneath.
- **Private:** the feed shows the tool, the claim's number and the time, never a customer's words.
- **Stopping:** an engineer can stop the agent or payouts, and has to say why. Only a senior handler can start them again.
- **Budget:** the claim agent switches off at A$5 a day. Engineers can lower that, but not raise it.

## Rationale

- What the agents are doing comes before anyone has to read a score.
- Stopping is safe. Starting again is a business decision.
- Anyone can sign in as the demo's engineer, and model calls are a real bill.

## Alternatives

- **Open on the test scores:** this was the first design, but it doesn't say whether the agent is fit to run.
- **Let engineers restart payouts:** that belongs to senior handlers.

## Implications

- Raising the budget is a code change.
- The budget counts only the claim agent, so the AWS budget alert sits behind it.

## Review

Look at this again if a stop is ever too slow, or the other assistants' costs grow.

The console's controls are in [Assurance](../spec/assurance.md).
