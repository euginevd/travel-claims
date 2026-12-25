# 0005. PostgreSQL in every environment

**Status:** Superseded by [0030](../0030-aws-native-serverless.md). Decided 8 November 2026

## Context

The records, the agent's saved progress and its memory all needed a database.

## Decision

PostgreSQL in Docker locally, and a managed PostgreSQL database on AWS.

## Rationale

Docker locally matched the database on AWS.

## Implications

PostgreSQL stayed for local work; AWS moved to Aurora DSQL.
