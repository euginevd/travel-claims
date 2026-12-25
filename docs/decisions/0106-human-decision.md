# 0106. Human decision

**Status:** Accepted, 25 December 2026

Replaces [0020](archive/0020-senior-handlers-dispatch.md), [0068](archive/0068-test-handler-decides.md), [0074](archive/0074-internal-referrals-stay-internal.md) and [0076](archive/0076-human-decision.md).

## Context

The agent can decide most routine claims, but it shouldn't have the last word on the rest. Some referrals are about fraud.

## Risks

A customer is wrongly declined with nobody looking, or is tipped off that they're being investigated.

## Decision

Referrals, declines a customer disputes and anything over the approval limit go to a person.

- **Any handler:** decides a referral within the approval limit. That includes the demo's shared handler.
- **A senior handler:** turns the agent on for the live queue, and signs off what's over the limit.
- **Referrals about fraud:** the app never drafts a letter to the customer. It says there's nothing to ask, and the handler decides.

## Rationale

- Accountability under the General Insurance Code of Practice stays with a person.
- Turning the agent on decides many claims at once, so it sits with whoever holds the stop switch.
- Telling an attacker what was caught helps the next attempt.

## Alternatives

- **A demo handler who can only look:** deciding is the point of the demo, and the claims and money are made up.

## Implications

- Handlers are needed for as long as the app runs.
- Every decision screen shows the evidence, not only the verdict.
- Any visitor to the demo can decide a referral under the limit.

## Review

Look at this again if real claims or real money are ever used.

What goes to a person is in [Agents](../spec/agents.md).
