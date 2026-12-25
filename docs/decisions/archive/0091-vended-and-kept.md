# 0091. What the app takes from the landing zone, and what it keeps

**Status:** Superseded by [0117](../0117-landing-zone.md), 25 December 2026. Accepted 20 December 2026.

## Context

Decisions 79 and 82 put the app on vended accounts. The landing zone also vends a tool gateway and agent identities, and some of those don't fit this app.

## Decision

The app takes the accounts, deploy and plan roles, state bucket, permissions boundary, network, KMS key and Bedrock's logging setting. It keeps its own AgentCore gateways, memory and identities.

Each environment's settings are in `infra/aws/_settings/<environment>.json`, and replace every repository variable. A missing vended value stops the plan by name. A standalone account is dev only.

## Rationale

The vended gateway signs callers in with IAM. The app's gateways take a handler's own token, which is what stops the Copilot doing more than that handler may.

Settings in a file are reviewed like code. A repository variable set for the sandbox could otherwise reach prod.

## Implications

A deploy on the landing zone would fail today. [landing-zones #273](https://github.com/euginevd/landing-zones/issues/273) lists what it has to add first:

- Aurora DSQL, Textract, Cognito and S3 Vectors in its approved services, and the first three in the boundary.
- A KMS key policy that lets CloudWatch Logs and Aurora DSQL use the key.
- Network endpoints for Cognito and Textract, and a way for the agent to reach the api's API Gateway from the private network.
- The account's API Gateway logging role.

The landing zone's plan role is read-only and its environments take jobs from `main` only. So plans take no state lock, and a pull request there isn't planned until it merges.

On the landing zone, model calls name the app's own profile for that model (decision 100), and prices still go by the model's name, so the daily budget keeps working.
