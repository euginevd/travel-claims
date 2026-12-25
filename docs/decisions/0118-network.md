# 0118. Network

**Status:** Accepted, 25 December 2026

Replaces [0036](archive/0036-private-network.md), [0043](archive/0043-rest-api-with-waf.md), [0051](archive/0051-cloudfront-waf.md) and [0080](archive/0080-private-network-by-default.md).

## Context

Insurers run apps with no route to the internet. A private network is the main fixed cost, which a demo account doesn't need.

## Risks

Claim data can leave over the internet, or a caller goes around the web firewall.

## Decision

On the landing zone, the functions and the agent run in its private subnets, with no internet route.

- **Standalone accounts:** may use the public setting, which is their default.
- **API:** behind a REST API with its own firewall, rate limit and sign-in check, when that setting is on.
- **Websites:** the platform's firewall covers them when its setting is on. Their security headers are always there.

## Rationale

- It's what an insurer runs, and the landing zone carries the cost.
- Without its own firewall, a caller could skip the website's rules and go straight to the API.

## Alternatives

- **An HTTP API:** cheaper, but it can't have a firewall.
- **A firewall built by the app:** in an insurer, that belongs to the platform.

## Implications

- The design has to work with and without a private network.
- With the firewall settings off, the sites rely on their headers and the api's own checks.

## Review

Look at this again after the first deploy to the landing zone.

The settings are in [Platform](../spec/platform.md).
