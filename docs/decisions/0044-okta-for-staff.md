# 0044. Staff sign in with Okta

- Area: Platform
- Date: 2026-11-12

## Context

Staff in an insurer use one corporate sign-in.

## Decision

The staff and engineering pools federate with Okta by SAML, as reference code never switched on.

## Why

Insurers connect business apps to their corporate identity provider and keep IAM Identity Center for AWS access.

Instead of: Identity Center for the apps.

## Consequences

The SAML code showed the pattern and was never switched on.

## Status

Superseded by [0081](0081-entra-id-for-staff.md)
