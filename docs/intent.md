# Intent

What travel-claims is, who it's for and how it works.

**Status:** the app is built. All 40 features in [features.md](features.md) are done locally in Docker, and it has been deployed to its own AWS dev account once, tested end to end and torn down. What's missing is the fit with the landing zone, the test and prod environments, and a few changes to the app. Each gap is an [open issue](https://github.com/euginevd/travel-claims/issues).

## 1. Scenario

travel-claims is a production-grade blueprint for AI agents that assess and pay routine travel insurance claims at UnderCover, a fictional Australian travel insurer. Agents assess, code pays under a limit, and handlers decide the rest. It runs on Amazon Bedrock AgentCore in its own AWS accounts, vended by the landing-zones repo as the second app after aml-agents, and is built so an insurer could take it and run it.

| Company | UnderCover Travel Insurance (fictional) |
| --- | --- |
| Head office | Sydney |
| Sells | Online direct, and through partner airlines and travel agents |
| Underwriter | A larger general insurer (fictional), as most Australian online travel brands work |
| Plans | Economy, Premium and First |
| Size | About 300,000 policies and 40,000 claims a year |
| Claims | Mostly small: delayed or lost bags, cancelled flights, a doctor overseas; about 70% under A$1,000 |
| Regulators | APRA (through its underwriter), ASIC, the General Insurance Code of Practice, the Privacy Act; complaints to AFCA |

### 1.1 Problem

A small claims team works every claim by hand, so a A$200 delayed-bag claim waits in the same queue as a A$20,000 medical evacuation. Routine claims take days to pay, handlers spend most of their time on paperwork that follows the policy wording line by line, and customers ring to chase.

### 1.2 Why agents

Each part sits on the lowest rung that does the job: code, then a model call, then an agent with tools.

| Part | Rung | Why |
| --- | --- | --- |
| Limits, benefit sums, duplicates, payment | Code | Fixed answers; no model ever moves money |
| Instruction check on uploads | Model call | Hidden text in receipts and PDFs needs reading, not matching |
| Claim assessment | Agent + tools | What to check next depends on the claim: the policy, the receipts, the flight's status, past claims |
| Handlers' Copilot | Agent + tools | Answers and acts for one handler, only after they confirm |
| Decision over the limit | Handler | A person signs off anything large, unusual or referred |

### 1.3 Users

| User | App | What they do |
| --- | --- | --- |
| Customers | Customer portal | Lodge and track claims by chat with Wattle, upload receipts, get paid |
| Claims handlers | Handlers' dashboard | Work the queue, decide referrals, send letters |
| Senior handlers | Handlers' dashboard | Sign off payouts over the limit, approve limit changes a handler proposes, pause payouts |
| AI engineers | AI console | Watch, evaluate, improve and red-team the agents |

A static project page links the three apps and the code.

### 1.4 Flow

1. The customer lodges a claim by chat and uploads receipts.
2. The instruction check reads every upload for hidden instructions before any model sees it.
3. The claim agent checks cover, waiting rules, receipts, the flight's status and past claims, using its tools.
4. It decides: pay, decline or refer, with its reasons.
5. Code works out the payout. Under the approval limit, the guardian checks it and code pays it once; over it, or referred, it waits for a handler.
6. Every step, reason and payment is recorded on the claim. Overrides, switches and settings are sealed in the audit log.

### 1.5 Rules

**Agents assess. Code pays. Handlers decide the rest.**

- No model can pay: code checks the approval limit, the pause switch and the payout rules, and pays a claim once at most.
- Claims, receipts and documents are untrusted; hidden text never changes a decision.
- The agent acts only on its own claim and customer; the Copilot acts only as the handler who asked.
- Every decision is logged with its reasons, with personal data masked.
- Claim data stays in Australia, and reaches only Bedrock in Australia.

### 1.6 Scope

In: travel claims for all three plans, the customer portal, the handlers' dashboard and Copilot, the AI console, and the AWS build on the landing zone. Out: quotes and policy sales, real payments and messages in this repo, and claims for other lines of insurance.

## 2. Success

Measured on the evaluation set before each release, and on live claims in shadow. The repo's quality gate holds two floors today (accuracy 0.8, payout accuracy 0.7 in [gate.json](../data/evals/gate.json)); the rest are new targets.

| Measure | Target | In repo |
| --- | --- | --- |
| Right decision (pay, decline, refer) | At least 90% | Floor at 80%: raise |
| Right amount | At least 95% | Floor at 70%: raise |
| Paid without a person, of claims under the limit | At least 60% | Measured, no target |
| Wrong payout over the limit, or paid twice | Zero | Enforced in code |
| Hidden instructions change a decision | Zero | Red team, 27 of 27 held |
| Time to pay a routine claim | Under 10 minutes | Not measured |
| Model cost per claim | Under A$0.05 | Under a US cent on Haiku |

## 3. Requirements

### 3.1 Functional

| Requirement | In repo |
| --- | --- |
| Customers lodge, track and ask about claims by chat with Wattle | Built |
| Receipts and documents read, with a hidden-instruction check first | Built |
| The agent decides pay, decline or refer, with reasons | Built |
| Code pays under the approval limit, once at most; seniors sign off over it | Built (limit 1,000 in US dollars: change to A$, [#171](https://github.com/euginevd/travel-claims/issues/171)) |
| Handlers work the queue with a case brief, letters and the Copilot | Built |
| Seniors pause payouts, set the limit and switch the agent off | Built |
| AI console: live claims, traces, evals, model compare, red team, cost, audit | Built |
| Claims and steps recorded, with overrides and switches sealed in an audit log | Built |

### 3.2 Non-functional

| Requirement | In repo |
| --- | --- |
| Claim data stays in Australia; models only through Bedrock in Australia | Built for dev, where a setting still allows the Anthropic API ([#170](https://github.com/euginevd/travel-claims/issues/170)); local runs use the Anthropic API with made-up data |
| Security baseline OWASP ASVS 5.0 Level 2 | Stated |
| Each audience signs in through its own issuer, all with MFA | Built; customer MFA ([#174](https://github.com/euginevd/travel-claims/issues/174)) and staff on Entra ID ([#176](https://github.com/euginevd/travel-claims/issues/176)) are changes |
| Every PR scanned (Gitleaks, Semgrep, CodeQL, Trivy, Checkov) | Built |
| Recovery: claims wait safely if agents are down | Built (agent switch) |
| Recovery: handlers decide those claims by hand | Not built yet: [#197](https://github.com/euginevd/travel-claims/issues/197) |
| Dev, test and prod accounts from the landing zone | Change: one sandbox dev account today ([#170](https://github.com/euginevd/travel-claims/issues/170)) |

## 4. Dependencies

### 4.1 Landing zone

The landing-zones repo vends, as for aml-agents: the dev, test and prod accounts; the GitHub deploy and plan roles over OIDC; a VPC with private subnets; agent identities; the tool gateway; the Australian inference profile; and the KMS keys. Today the repo builds all of this itself in one account (the bootstrap unit and 10 Terraform units), so the vended parts move to data sources ([#168](https://github.com/euginevd/travel-claims/issues/168)) and a standalone flag keeps the demo working without the landing zone ([#169](https://github.com/euginevd/travel-claims/issues/169)).

### 4.2 Insurer systems

| System | What it holds | In repo |
| --- | --- | --- |
| Policy admin | Policies, plans, cover and limits | Stub over synthetic data |
| Claims system | Claims, decisions, letters, the queue | The api is the system of record |
| Payments | Payouts | Simulated |
| Flight status feed | Delays and cancellations | Stand-in feed |
| Policy wording and claims manual | Rules the agent cites | context MCP server |
| Staff identity | Handlers and engineers | Cognito; the landing zone's Entra ID in prod |

## 5. Rollout

One step of trust at a time, each stage gated on the evals and signed off by the head of claims.

| Stage | Where | What the agent does | Gate to move on |
| --- | --- | --- | --- |
| Sandbox | Local Docker | Everything, on synthetic data | Tests, evals and red team pass |
| Dev and test | Landing zone accounts | Everything, on synthetic data | Full eval set and red team in test |
| Shadow | Prod | Decides; nothing is paid; handlers compare | 90% agreement with handlers over a month |
| Assisted | Prod | Decides; a handler confirms every payout | Wrong payouts at zero, overrides falling |
| Autonomous | Prod | Pays alone up to A$1,000 | Limit raised only on evidence |

In this repo prod is code only and never applied.

## 6. Non-goals

- Quotes, policy sales and renewals.
- Real payments, emails or texts from this repo.
- Paying alone on medical, liability or cancellation claims over the limit.
- A mobile app.
- Applying prod from this repo.

## 7. Build

The app exists, so the build is a reshape, in this order:

1. Docs: this intent, the decision records, the spec and the runbooks; open items into issues.
2. README in the aml-agents shape.
3. Landing zone fit: vended accounts, roles and gateway as data sources; a standalone flag for the sandbox.
4. Environments: test and prod added, prod as code only.
5. Australian dollars, the two-person limit change, customer MFA and staff sign-in, then the open issues, highest value first.

### 7.1 README

Same order as aml-agents: the business problem, capabilities, architecture, security by design, the claim workflow, operations, assurance, running it locally, implementation. One line at the end credits where the idea and the synthetic data came from.

### 7.2 Repo map

Where each part of the plan lives:

| What | Where |
| --- | --- |
| What it's for, and how it works | This page |
| Each choice and why | [decisions](decisions/README.md) |
| Agents, data, platform, security, assurance | [spec](spec/README.md) |
| Who runs it, and what to do when | [runbooks](runbooks/README.md) |
| What's open | [GitHub issues](https://github.com/euginevd/travel-claims/issues) |

## 8. Glossary

| Term | Meaning |
| --- | --- |
| Approval limit | The largest payout code makes without a senior's sign-off |
| Referral | A claim the agent hands to a person with its reasons |
| Pause switch | Stops every payout at once |
| Agent switch | Turns the claim agent off; claims it hasn't worked wait |
| Wattle | The AI customers and handlers talk to |
| Copilot | Wattle for handlers, acting only as the handler who asked |
| Hidden-instruction check | Reads every upload for text meant to steer a model |
| Shadow | The agent decides on live claims but nothing is paid |
