# 0030. AWS-native serverless, close to $0 idle

- Area: Platform
- Date: 2026-11-11

## Context

The app sits idle between uses, and idle servers cost money.

## Decision

Lambda and AgentCore Runtime, Aurora DSQL (IAM sign-in, built once from the models), DynamoDB for checkpoints (a week), settings in an SSM SecureString, CloudWatch alarms and CloudTrail's free history.

## Why

The demo runs almost nothing between uses, and each piece scales without change.

Instead of: EKS, Supabase or a paid secure target.

## Consequences

Close to nothing is billed while it's idle. Cold starts are part of the price.

## Status

Accepted
