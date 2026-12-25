# 0051. CloudFront WAF on or off, from the platform's Firewall Manager

**Status:** Superseded by [0118](../0118-network.md), 25 December 2026. Accepted 12 November 2026.

## Context

The sites need a WAF in an insurer and not in a demo.

## Decision

`CLOUDFRONT_WAF=off` (the default here) puts no WAF on the sites, which keep every security header; `on` tags each distribution for the platform's Firewall Manager policy (known mistake 45).

## Rationale

The Free plan refused this build's headers policy, and an insurer's WAF is the platform's.

Instead of: the CloudFront Free plan, or a workload-built web ACL.

## Implications

With the setting off, the sites rely on their headers and the api's own checks.
