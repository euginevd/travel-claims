# 0117. Landing zone

**Status:** Accepted, 25 December 2026

Replaces [0041](archive/0041-consume-the-platform.md), [0046](archive/0046-troubleshoot-role.md), [0079](archive/0079-environments-from-the-landing-zone.md), [0082](archive/0082-standalone-flag.md), [0090](archive/0090-narrow-deploy-role.md) and [0091](archive/0091-vended-and-kept.md).

## Context

Network, keys, web protection and backups are shared by every app in an insurer. The app also has to run in an account with no landing zone.

## Risks

The app and the platform both own the same piece, or a deploy can change more than it should.

## Decision

The landing zone vends the dev, test and prod accounts, and the app uses what it gives. Prod is never deployed from this repo.

- **From the platform:** accounts, deploy and plan roles, state storage, the permissions boundary, network and key.
- **Kept by the app:** its own tool gateways, agent memory and identities.
- **Settings:** one file for each environment. A missing value stops the plan.
- **Deploy role:** grants only what the Terraform uses, and a test checks it.
- **Finding faults:** a read-only role, for an hour at a time.
- **No landing zone:** one flag builds the missing pieces, for dev only.

## Rationale

- Building the platform's pieces here blurs who owns them.
- The app's own gateway takes a handler's token, which the platform's doesn't.
- Settings in a file are reviewed like code.

## Alternatives

- **Use the developer's own login to find faults:** it could change anything.

## Implications

- **A deploy to the landing zone would fail today.** What it has to add first is in [landing-zones #273](https://github.com/euginevd/landing-zones/issues/273).
- A new AWS service needs a change to the deploy role in the same pull request.
- The deploy role hasn't been used yet, so the first deploy may need a permission added.

## Review

Look at this again when the landing zone is ready for a first deploy.

What the app expects is in [Platform](../spec/platform.md).
