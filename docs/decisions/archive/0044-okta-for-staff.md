# 0044. Staff sign in with Okta

**Status:** Superseded by [0081](../0081-entra-id-for-staff.md). Decided 12 November 2026

## Context

Staff in an insurer use one corporate sign-in.

## Decision

The staff and engineering pools federate with Okta by SAML, as reference code never switched on.

## Rationale

Insurers connect business apps to their corporate identity provider and keep IAM Identity Center for AWS access.

Instead of: Identity Center for the apps.

## Implications

The SAML code showed the pattern and was never switched on.
