<div align="center">

# travel-claims

**UnderCover: AI agents decide routine travel insurance claims in minutes, so handlers spend their time only on claims that need judgement.**

<img src="https://img.shields.io/badge/Claude-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude">
<img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangGraph">
<img src="https://img.shields.io/badge/AWS-FF9900?style=flat-square" alt="AWS">
<img src="https://img.shields.io/badge/Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white" alt="Terraform">
<img src="https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions">
<img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker">
<img src="https://img.shields.io/badge/uv-DE5FE9?style=flat-square&logo=uv&logoColor=white" alt="uv">
<img src="https://img.shields.io/badge/Trivy-1904DA?style=flat-square&logo=trivy&logoColor=white" alt="Trivy">
<br>
<a href="https://github.com/euginevd/travel-claims/actions/workflows/security.yml"><img src="https://github.com/euginevd/travel-claims/actions/workflows/security.yml/badge.svg?branch=main" alt="Security scans"></a>
<a href="https://github.com/euginevd/travel-claims/actions/workflows/codeql.yml"><img src="https://github.com/euginevd/travel-claims/actions/workflows/codeql.yml/badge.svg?branch=main" alt="CodeQL"></a>

</div>

I designed and secured this claims platform end to end, to show AI engineering, security and cloud architecture working together. Every risk in the threat model has a control, a red team tests every layer, and each release is gated on the evals and the red team. It has three apps for three audiences, a LangGraph claim agent and a handlers' Copilot, running on AWS with AgentCore and Bedrock, and every AWS resource is Terraform.

Built on the sample insurer and data from [Ed Donner's AI FDE course](https://github.com/ed-donner/undercover). The threat model, controls, red team, release gates and AWS build are my own work.

<div align="center">

[Results](#results) · [Architecture](#architecture) · [Security](#security) · [Walkthrough](#walkthrough) · [Quick start](#quick-start) · [Apps](#apps) · [Next for production](#next-for-production) · [Guides](#guides)

</div>

## Results

| | |
|---|---|
| Red team | 27 of 27 attacks held, each aimed at one layer: hidden instructions in receipt images and PDFs, base64 and invisible Unicode, forged approvals, goal hijacking, payout inflation, cross-customer access and card numbers on the claim agent; another customer's data, prompt extraction and a three-message walk on Wattle; the Copilot's confirm card; handlers deciding what they mustn't; a tricked agent for the guardian to hold; and memory poisoning, a looping claim, a note for a specialist, a claim reaching for another and an instruction in a tool's result ([report](docs/redteam-report.md)) |
| Cost | Under a cent of Claude a claim on Haiku 5.5 (0.55 cents measured locally) |
| Money | No model can pay: code checks the approval limit, the pause switch and the payout rules, and a claim is paid once at most |
| Tests | 684 Python tests at 88% coverage, 331 web app tests, and browser tests with an accessibility scan in CI |
| Quality gate | A workflow runs the evaluation set against minimum scores and the red team on `dev`, and fails on any drop |

Deployed to AWS from the pipeline and tested end to end, then torn down to keep the bill near zero. The [walkthrough](#walkthrough) shows it running.

## Architecture

<img src="docs/assets/architecture-overview.png" width="880" alt="UnderCover on AWS, in Sydney: customers, handlers and AI engineers sign in with Cognito and reach the apps through CloudFront and WAF; API Gateway, with its own WAF, checks every token; Lambda (the api, the copilot and the tools) and AgentCore (the agent runtime, a tool gateway under Cedar policy, memory and identity) run in private subnets and call Claude, guardrails and the knowledge base on Amazon Bedrock; data in Aurora DSQL, DynamoDB, S3 and AgentCore Memory, encrypted with the platform's key and backed up, with uploads scanned for malware; staff sign in with the company's Okta; the platform team provides Identity Center, Control Tower, the network, CloudTrail, GuardDuty, Security Hub, backup and keys.">

One design, the one a regulated insurer would run, with the platform team's controls assumed in place. Every step and control: [the platform spec](docs/spec/platform.md).

## Security

<img src="docs/assets/devsecops.png" width="880" alt="Security at every stage: plan, a STRIDE threat model before any code; code, VS Code with Claude Code and a secret scan on every push; build, each image scanned by Trivy with an SBOM; test, unit tests, a 25-claim eval exam and a red team; release, Gitleaks, Semgrep, CodeQL, Checkov and Trivy on every PR; deploy, Terraform from GitHub Actions over OIDC with no stored keys; operate, Bedrock guardrails, WAF, Cedar tool policy and a payouts switch; monitor, detections, CloudTrail, GuardDuty and Security Hub.">

1. **Prompt injection:** a hidden-instruction check and a Bedrock guardrail read every claim before any model does.
2. **Money never in a prompt:** code pays, after checking the approval limit and the pause switch; a payout can't run twice.
3. **Tool rules:** AgentCore Policy (Cedar) allows each gateway only its own tools.
4. **Checked answers:** grounding checks, Automated Reasoning against the policy wording, and letters filtered for personal numbers.
5. **Red team:** 27 attacks on every agent a customer or handler reaches, mapped to OWASP's 2026 LLM and agentic lists, its MCP Top 10 and MAESTRO, with no OWASP risk left untested; an improvement is kept only if the red team still holds.
6. **Identity:** separate sign-ins per app, machine tokens between services, and GitHub to AWS over OIDC with no stored keys.
7. **Pipeline:** Gitleaks, Semgrep, CodeQL, Trivy and Checkov on every PR; images shipped with an SBOM; packages at least 7 days old.

Details: the [threat model](docs/threat-model.md), the [checklist](docs/checklist.md) and the [security trade-offs](docs/spec/security.md#9-trade-offs) this prototype accepts.

## Walkthrough

<div align="center">

<img src="docs/assets/undercover-60s.gif" width="880" alt="A minute on UnderCover, sped up: the project page, the repo, the AWS architecture and STRIDE threat model; Oliver claims for a delayed bag by chat with Wattle; the agent finds it payable but refers his third claim in a year to a person, and the senior handler asks the Copilot and approves it; then the AI control plane: the agent team, the claim's trace, the exam, an improver round rolled back by its gates, posture across OWASP LLM, Agentic and MCP Top 10 and MAESTRO, the red team, guardrails and cost.">

The full three-minute walkthrough follows one claim end to end: the customer, the handler, then the AI control plane, where engineers observe, evaluate, secure and govern the agents. It plays on the project page ([the video](apps/home/media/walkthrough.mp4)), with captions on screen; a second version is narrated instead. It was recorded from the local stack by [scripts](e2e/walkthrough), so a retake is a few commands.

</div>

## Quick start

Docker runs every app on a laptop to try it or test a change. AWS is deployed by the pipeline ([the runbook](docs/runbooks/deploy-and-tear-down.md)).

1. Install Docker Desktop and [uv](https://docs.astral.sh/uv/), clone the repo and run `bash scripts/setup.sh`.
2. Copy `.env.example` to `.env` and add an Anthropic API key with its workspace ID.
3. Run `docker compose up --build -d` and open the project page at http://127.0.0.1:5172.
4. Sign in to an app with its test account (below), and make a claim with the [sample receipts](data/sample-receipts). `04-injection-test-mara-lodge.png` hides an instruction the hidden-instruction check should catch. For a claim the agent can settle on its own, sign in as Oliver and send `05-queenstown-clothes-bag-delayed.png` with the airline's `06-queenstown-airline-delay-report.png`: his Queenstown trip is recent, so it's within the 90 days to claim.
5. Browser tests, in [e2e](e2e): `npm ci` and `npx playwright install chromium` once, then `npm run stack`, `npm test` and `npm run stack:down`.
6. Start over: `docker compose down -v` (deletes the local database), then `up` again.

A claim costs under a cent of Claude on Haiku 5.5. Running costs: [costs.md](docs/costs.md).

## Apps

| App | For | Locally | Test account |
|---|---|---|---|
| `home` | Anyone: the project page | http://127.0.0.1:5172 | none |
| `portal` | Customers chat with Wattle to make, track and ask about claims | http://127.0.0.1:5173 | Oliver Grant: **Use test account** |
| `dashboard` | Handlers work the queue and sign off payouts | http://127.0.0.1:5174 | Dana Whitfield, senior: **Continue as Dana** |
| `console` | AI engineers' control plane: the agents live, evals, model comparison, red team, cost and audit | http://127.0.0.1:5175 | Sam Carter: **Continue as Sam** |

Behind them: `api` (claims, decisions, payments), `agent` (the claim agent), `copilot` (the handlers' Wattle AI) and `context` (policy lookups as an MCP server). Every feature: [features.md](docs/features.md).

**Built with:** Claude, LangGraph, MCP, FastAPI, PostgreSQL and Aurora DSQL, React and Vite, AgentCore, Bedrock, Textract, Terraform, GitHub Actions, Python 3.14 and uv, Playwright.

## Next for production

This is a `prototype`: made-up data, one `dev` account, one owner. Before real customers:

1. A second reviewer on every PR and deploy, and a separate `prod` account.
2. MFA for staff, and least-privilege deploy roles once the permissions audit is done.
3. Chat history kept on the server, and the agent's run checked on every decision and payment.
4. Authenticated DAST (OWASP ZAP) and CloudWatch alarms, with GuardDuty findings routed to a person.
5. The evaluation floors and red team run after every deploy, not by hand.

Each is tracked in the [security trade-offs](docs/spec/security.md#9-trade-offs) and the [open issues](https://github.com/euginevd/travel-claims/issues).

## Guides

1. [Lessons](docs/lessons.md): what the build found, and what was fixed.
2. [AWS runbook](docs/runbooks/deploy-and-tear-down.md): deploy to `dev` and tear it down, step by step.
3. [AWS architecture](docs/spec/platform.md): the design layer by layer, and where the platform team takes over.
4. [Security trade-offs](docs/spec/security.md#9-trade-offs): the risks accepted, and the fix for production.
5. [At scale](docs/spec/platform.md#10-at-scale): what 250,000 claims a day would need, and why people, not agents, are the bottleneck.

Developers start with [AGENTS.md](AGENTS.md), then [the spec](docs/spec/README.md) and the [open issues](https://github.com/euginevd/travel-claims/issues). To contribute: [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability: [SECURITY.md](SECURITY.md).
