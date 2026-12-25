# 0077. Python, LangGraph, FastAPI and React

**Status:** Superseded by [0116](../0116-hosting.md), 25 December 2026. Accepted 20 December 2026.

## Context

The app needs agents that use tools, an api and three web apps.

## Decision

Python for the services, LangGraph for the claim agent and the Copilot, FastAPI for the api, and React with Vite for the apps.

## Rationale

They're built and tested, and none of them ties the app to one model provider.

## Implications

Two languages, each with its own checks. LangGraph decides which Python version works (decision 9).
