# 0113. Sign-in

**Status:** Accepted, 25 December 2026

Replaces [0010](archive/0010-separate-customers-and-staff.md), [0012](archive/0012-separate-ai-engineers.md), [0081](archive/0081-entra-id-for-staff.md) and [0088](archive/0088-customer-mfa.md).

## Context

Customers and handlers use the same claims with very different rights. The people who change the agent aren't the ones who work claims.

## Risks

A customer reaches the staff tools, or a stolen password opens someone's claims.

## Decision

Each group has its own app and its own sign-in.

- **Customers:** a password and a code from an authenticator app, from the first sign-in.
- **Staff:** the insurer's Entra ID, which also enforces a second step. It's written and *not switched on*. Cognito signs staff in until then.
- **Engineers:** their own console and sign-in, which open nothing in the claims apps.

## Rationale

- A customer's token fails the staff app's first check, so one bug can't open the queue.
- An insurer already runs its staff sign-in and second step.
- Codes from an app can't be intercepted the way texts can.

## Alternatives

- **One app with a role for each person:** one missed check would open everything.

## Implications

- There are three apps and three sign-ins to run.
- Entra ID still needs a page that sends staff to sign in, which isn't built.
- On AWS, the portal's demo button and the red team stop working, because both sign in as a customer with only a password. Locally nothing changes.

## Review

Look at this again when Entra ID is switched on, or the red team has to run on AWS.

The controls are in [Security](../spec/security.md).
