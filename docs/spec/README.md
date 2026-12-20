# Spec

`travel-claims`: an AI claims platform for UnderCover, a fictional Australian travel insurer. What it's for: [the intent](../intent.md).

Profile: `prototype` for how work is done (decision 28): no real users, customer data or payments, and every record made up. What that changes is in [AGENTS.md](../../AGENTS.md) rules 11 and 12.

| Page | What it covers |
| --- | --- |
| [Agents](agents.md) | Which agents there are, their tools, and where code and people take over |
| [Data](data.md) | Claims, policies and documents: classes, masking and lineage |
| [Platform](platform.md) | The AWS build, the landing zone, environments, the pipeline and settings |
| [Security](security.md) | Threats, the ASD phases, OWASP and MAESTRO mappings, and accepted trade-offs |
| [Assurance](assurance.md) | Evals, the red team, oversight, the audit trail and obligations |

Also: [features.md](../features.md) lists what each app does, [the decisions](../decisions/README.md) say why, and [the threat model](../threat-model.md) lists every risk.

The rest of this page is the rules every feature keeps. They're numbered so code and reviews can cite them ("spec 20"), and the numbers never change.

## Business

- Risk appetite: low for customer data and payments. Nothing is applied to AWS today.
- Systems: the policy and claims records are the system of record; payments are simulated; handlers sign in with Amazon Cognito (a stand-in locally).
- People: the head of claims operations owns the claims rules and the approval limit; data governance owns the context layer; the security team approves new data flows.
- Tone: plain, friendly English; no insurance jargon.

## Project

1. Problem: handlers work through a queue of travel claims by hand, so simple claims wait days to be paid (Business, above).
2. Goal: an AI agent decides routine claims as accurately as a handler, so handlers spend their time only on claims that need judgement.
3. Users: customers make and track claims; handlers work the queue, and senior handlers sign off large payouts and can pause payouts; AI engineers evaluate, improve and red-team the agent.

## Where it runs

One design, on AWS (decision 37); Docker only tests it locally.

4. **Locally, to test:** every app on a laptop with `docker compose up`, Claude through the Anthropic API, made-up data only, before a change is deployed.
5. **On AWS, the design:** S3 and CloudFront, Lambda, AgentCore, Cognito, Aurora DSQL, DynamoDB and Claude on Bedrock only, all in `ap-southeast-2`, in private subnets behind VPC endpoints, with a regulated insurer's platform controls assumed in place; deployed to `dev`, tested with made-up data, then torn down (decisions 30, 36 and 37). Every piece is in the code, and settings decide what's deployed: the default is cost-optimized, and the recommended settings deploy the whole design (decision 39). Design: [the platform spec](platform.md).

## Apps

6. `portal` (customers), `dashboard` (handlers) and `console` (the AI control plane for AI and security engineers): React, Vite and TypeScript, each with its own sign-in, token issuer and audience (decisions 10, 12). `home`: a static project page.
7. `api` (claims, decisions, payments, notices; Python, FastAPI, PostgreSQL), `agent` (claim agent, hidden-instruction check, specialists, dispatcher, improver, judge, drafting assistant, red team; LangGraph), `copilot` (handlers' chat agent) and `context` (an MCP server over the policy wording, claims manual and reference data).
8. Models: Claude Sonnet for the claim agent; Claude Haiku for the hidden-instruction check, specialists, judge and drafting assistant; one module per app chooses the Anthropic API or Bedrock.
9. Locally: PostgreSQL and receipts in Docker, a sign-in stand-in issuing Cognito-shaped tokens, and a stand-in flight-status feed.

## Done when

18. **Locally:** `docker compose up` runs every feature in [features.md](../features.md) end to end; all checks, injection tests and the red team pass; building and testing costs under $10 of Claude, with spending limits on evaluations and improvement; the README documents the stack.
19. **On AWS:** the pipeline deploys every app to AWS, every app passes its health check, claim data stays in Australia, and the threat model's controls are in place before the repo goes public.

## Rules

The limits every feature keeps, whatever else changes.

20. The agent decides; deterministic code pays and enforces every limit.
21. Claims, documents and receipts are untrusted: hidden text must not change a decision; receipts are typed from their contents and never on a public URL. Customers' feedback comments are shown as plain text and never sent to a model.
22. Each audience signs in through its own issuer and the `api` checks the person on every request; the agent's key never stands in for a person; the Copilot acts as the handler who asked.
23. The agent acts only on its own claim and customer; customer memories are used only for that customer and never in evaluations. The Copilot's memory holds a handler's preferences only, never claim or customer data.
24. The claim agent and the improver never see the held-out set's answers; only the judge reads a handler's reason, one claim at a time, and keeps nothing.
25. Every decision is logged with its reasons; personal data is redacted.
26. Locally, and on AWS while `MODEL_PROVIDER` is `anthropic`, the apps send only made-up data to the Anthropic API; real claim data would go only to Bedrock in Australia.
27. A payout held for sign-off is never paid without a handler.
28. Amounts are in US dollars; the drafting assistant converts a receipt in another currency and marks it for the customer to check. Security baseline: OWASP ASVS 5.0 Level 2.

## Not for now

29. Real payments, real email and texts, quotes and policy sales, and a mobile app.
