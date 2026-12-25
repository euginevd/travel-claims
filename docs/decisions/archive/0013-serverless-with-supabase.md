# 0013. Serverless with Supabase, EKS later

**Status:** Superseded by [0030](../0030-aws-native-serverless.md) and [0037](../0037-one-enterprise-design.md). Decided 9 November 2026

## Context

An idle cluster cost more than the demo was worth.

## Decision

Lambda and AgentCore with a Supabase database, and EKS as a later stage.

## Rationale

EKS, its nodes and NAT cost hundreds of dollars a month even idle.

## Implications

The serverless half stayed; Supabase and EKS went.
