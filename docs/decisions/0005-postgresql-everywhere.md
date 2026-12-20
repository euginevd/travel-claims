# 0005. PostgreSQL in every environment

- Area: Build
- Date: 2026-11-08

## Context

The records, the agent's saved progress and its memory all needed a database.

## Decision

PostgreSQL in Docker locally, and a managed PostgreSQL database on AWS.

## Why

Docker locally matched the database on AWS.

## Consequences

PostgreSQL stayed for local work; AWS moved to Aurora DSQL.

## Status

Superseded by [0030](0030-aws-native-serverless.md)
