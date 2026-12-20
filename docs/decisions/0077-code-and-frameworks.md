# 0077. Python, LangGraph, FastAPI and React

- Area: Build
- Date: 2026-12-20

## Context

The app needs agents that use tools, an api and three web apps.

## Decision

Python for the services, LangGraph for the claim agent and the Copilot, FastAPI for the api, and React with Vite for the apps.

## Why

They're built and tested, and none of them ties the app to one model provider.

## Consequences

Two languages, each with its own checks. LangGraph decides which Python version works (decision 9).

## Status

Accepted
