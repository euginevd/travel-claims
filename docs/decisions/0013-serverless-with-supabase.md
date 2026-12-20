# 0013. Serverless with Supabase, EKS later

- Area: Platform
- Date: 2026-11-09

## Context

An idle cluster cost more than the demo was worth.

## Decision

Lambda and AgentCore with a Supabase database, and EKS as a later stage.

## Why

EKS, its nodes and NAT cost hundreds of dollars a month even idle.

## Consequences

The serverless half stayed; Supabase and EKS went.

## Status

Superseded by [0030](0030-aws-native-serverless.md) and [0037](0037-one-enterprise-design.md)
