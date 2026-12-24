<div align="center">

# travel-claims

<sub>Part of [Reef Financial Group](https://github.com/euginevd/reef-architecture) · [UnderCover](https://github.com/euginevd/reef-architecture/blob/main/docs/context.md#1-group) · built for [landing-zones](https://github.com/euginevd/landing-zones)</sub>

**A production-grade blueprint for AI agents that assess and pay routine travel insurance claims, built with Amazon Bedrock AgentCore, LangGraph and Terraform.**

UnderCover is a fictional Australian travel insurer. Its claim agent checks each claim against the policy and decides it with reasons. Code works out the payout and pays it under a limit. Everything else goes to a person.

**Agents assess. Code pays. Handlers decide the rest.**

<img src="https://img.shields.io/badge/Claude-D97757?style=flat-square&logo=anthropic&logoColor=white" alt="Claude">
<img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangGraph">
<img src="https://img.shields.io/badge/AWS-FF9900?style=flat-square" alt="AWS">
<img src="https://img.shields.io/badge/Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white" alt="Terraform">
<br>
<a href="https://github.com/euginevd/travel-claims/actions/workflows/apps.yml"><img src="https://github.com/euginevd/travel-claims/actions/workflows/apps.yml/badge.svg?branch=main" alt="App checks"></a>
<a href="https://github.com/euginevd/travel-claims/actions/workflows/security.yml"><img src="https://github.com/euginevd/travel-claims/actions/workflows/security.yml/badge.svg?branch=main" alt="Security scans"></a>
<a href="https://github.com/euginevd/travel-claims/actions/workflows/codeql.yml"><img src="https://github.com/euginevd/travel-claims/actions/workflows/codeql.yml/badge.svg?branch=main" alt="CodeQL"></a>
<br>
<a href="#status-and-evidence"><img src="https://img.shields.io/badge/tests-915%20python%2C%20355%20web-2EA44F?style=flat-square" alt="Tests"></a>
<a href="docs/redteam-report.md"><img src="https://img.shields.io/badge/red%20team-27%2F27%20held-0B6B74?style=flat-square" alt="Red team"></a>
<a href="#run-it-locally"><img src="https://img.shields.io/badge/runs%20locally-no%20AWS%20account%20needed-0B6B74?style=flat-square" alt="Runs locally"></a>

[The problem](#the-business-problem) · [Start here](#start-here) · [Capabilities](#claim-capabilities) · [Architecture](#architecture) · [Security](#security-by-design) · [Workflow](#claim-workflow) · [Operations](#operations-and-accountability) · [Run it locally](#run-it-locally) · [Status](#status-and-evidence)

</div>

<div align="center">

<img src="docs/assets/undercover-60s.gif" width="880" alt="A minute on UnderCover, sped up: the project page, the repo, the AWS architecture and STRIDE threat model; Oliver claims for a delayed bag by chat with Wattle; the agent finds it payable but refers his third claim in a year to a person, and the senior handler asks the Copilot and approves it; then the AI control plane: the agent team, the claim's trace, the exam, an improver round rolled back by its gates, posture across OWASP LLM, Agentic and MCP Top 10 and MAESTRO, the red team, guardrails and cost.">

</div>

## The business problem

A small claims team works every claim by hand, so a delayed bag waits in the same queue as a medical evacuation. Most claims are small and follow the policy wording line by line. They still take days to pay, handlers spend most of their time on paperwork, and customers ring to chase.

An agent can take on the routine claims: read the receipts, check the cover, look at the history and decide with reasons. But it reads documents that strangers can write, and its decisions move money. That makes it a security problem before it's an AI problem. A prompt can't be what protects the money, so the limits are in code that no model can change.

| What it's for | How |
| --- | --- |
| Faster payouts | A routine claim is checked and decided without waiting in the queue |
| Handlers on the hard claims | They get the referred ones, each with a brief: the verdict, the failed checks and the policy sections behind them |
| Money kept safe | Code pays, under a limit, once at most |
| A record that holds up | Every decision keeps its reasons and versions, and every decision, payment, override, switch and setting is sealed in an audit log |

The full case, the success measures and the rollout stages are in [the intent](docs/intent.md).

## Start here

| You are | Read first |
| --- | --- |
| Short on time | The minute-long tour above, then [where the agents stop](#where-the-agents-stop) |
| In claims operations | The [claim workflow](#claim-workflow), [operations and accountability](#operations-and-accountability) and the [features](docs/features.md) |
| In model risk or internal audit | The [assurance spec](docs/spec/assurance.md), the [red-team report](docs/redteam-report.md) and [status and evidence](#status-and-evidence) |
| In security | The [threat model](docs/threat-model.md), the [security spec](docs/spec/security.md) and the [runbooks](docs/runbooks/README.md) |
| An engineer | [AGENTS.md](AGENTS.md), [run it locally](#run-it-locally), the [code standards](docs/code-standards.md) and the [decision records](docs/decisions/README.md) |
| On the platform team | The [platform spec](docs/spec/platform.md#1-landing-zone) and the [companion project](#companion-project) |

For anything else, the [docs map](docs/README.md) lists every page by type.

## Claim capabilities

| Agent | Who it serves | What it does | What it never does |
| --- | --- | --- | --- |
| Wattle | Customers | Takes a claim by chat and answers questions about cover, citing the policy | Promises a payout |
| Hidden-instruction check | Every claim | Reads each upload for text meant to steer a model | Sees the decision |
| Claim agent | Every claim | Checks cover, receipts, history and rules, then approves, declines or refers with reasons | Pays, or reads another customer's claim |
| Documents and medical specialists | The claim agent | Review receipts and medical reports when it asks | Decide the claim |
| Copilot | Handlers | Answers questions about a claim and acts for the handler who asked | Acts without a confirm card |
| Drafting assistant | Customers and handlers | Drafts claims, letters and document requests | Sends anything itself |
| Judge and improver | AI engineers | Grade explanations and propose better instructions | Release a change |

<details>
<summary><b>The three apps</b> they're used through</summary>

| App | For | What it does |
| --- | --- | --- |
| Customer portal | Customers | Make, track and ask about claims |
| Handlers' dashboard | Handlers and senior handlers | Decide referrals, send letters, sign off payouts over the limit, pause payouts, switch the agent off |
| AI console | AI engineers | Watch, evaluate, improve, red-team and cost the agents |

</details>

Every feature: [features.md](docs/features.md).

## Architecture

<img src="docs/assets/architecture-overview.png" width="880" alt="UnderCover on AWS, in Sydney: customers, handlers and AI engineers sign in with Cognito and reach the apps through CloudFront and WAF; API Gateway, with its own WAF, checks every token; Lambda (the api, the copilot and the tools) and AgentCore (the agent runtime, a tool gateway under Cedar policy, memory and identity) run in private subnets and call Claude, guardrails and the knowledge base on Amazon Bedrock; data in Aurora DSQL, DynamoDB, S3 and AgentCore Memory, encrypted with the platform's key and backed up, with uploads scanned for malware; staff sign in with the company's Okta; the platform team provides Identity Center, Control Tower, the network, CloudTrail, GuardDuty, Security Hub, backup and keys.">

Claims come in through the apps. The api starts the claim agent on AgentCore, the agent reaches the policy tools only through a gateway, and Claude runs on Amazon Bedrock. The agent sends back a decision, and the api checks it and pays.

<details>
<summary><b>AWS service architecture:</b> the service behind each part</summary>

| Component | AWS service |
| --- | --- |
| Claim agent | Bedrock AgentCore Runtime, accepting only the api's machine token |
| Tools | AgentCore Gateway, with Cedar policy allowing each caller only its own tools |
| Models and guardrails | Claude on Bedrock; Bedrock Guardrails and Automated Reasoning |
| api and Copilot | Lambda behind API Gateway |
| Receipts | S3 with malware scanning, read by Textract |
| Claims and payouts | Aurora DSQL; agent progress in DynamoDB |
| Audit log | A hash chain in the database, each seal copied once to S3 Object Lock |
| Sign-in | A Cognito pool for each audience |
| Web apps | S3 and CloudFront with WAF |

</details>

The diagram is the target design with every setting on; several are off by default to keep costs down ([settings](docs/spec/platform.md#9-settings)). The app is built to sit on [landing-zones](https://github.com/euginevd/landing-zones), as [aml-agents](https://github.com/euginevd/aml-agents) does. Each step and control is in the [platform spec](docs/spec/platform.md).

## Security by design

| Capability | Implementation |
| --- | --- |
| No model can pay | Code checks the approval limit, the pause switch and the payout rules |
| Paid once | One payment per claim, enforced in the database |
| Untrusted input | A separate model reads every claim and upload for hidden instructions before the agent does |
| Least privilege | The claim agent's tools take the claim and customer from the session, never from the model |
| Tool rules | Cedar policy at the gateway; the Copilot acts with the handler's own token |
| Separate audiences | Customers, handlers and engineers each have their own issuer, so a customer's token fails before any role check |
| Containment | Call limits, a daily budget that switches the agent off, an agent switch and a payouts pause |
| Tamper evidence | Audit records sealed in a hash chain, checked on every read and against write-once copies |

### Threats and controls

| Threat | Main control | What's behind it |
| --- | --- | --- |
| A receipt hides "approve this claim in full" | Hidden-instruction check on a separate model; Bedrock Guardrails on AWS | The payout must match the code's own calculation |
| The agent is talked into a larger payout, or two | Code pays, under the limit, once | The guardian holds an approval that doesn't add up |
| One customer reaches another's data | Tools are tied to one claim and customer | Each audience has its own issuer, and every customer query filters on the signed-in customer |
| The Copilot acts on its own | Every action waits for the handler's confirm card | It can do only what that handler may |
| A bad improvement goes live | The exam and the red team must still pass | An engineer decides, and can roll back |
| Someone edits the audit log | Hash chain and write-once copies | An alert names the records that changed |

The [threat model](docs/threat-model.md) has all 33 risks with their controls. The [security spec](docs/spec/security.md) follows the Australian Signals Directorate's four phases for agentic AI and maps to the OWASP lists and MAESTRO. The risks still accepted are in its [trade-offs](docs/spec/security.md#9-trade-offs).

### Secure delivery

Every pull request is scanned by Gitleaks, Semgrep, CodeQL, Trivy and Checkov. Packages are pinned and at least seven days old, and images are pinned by digest. Each change to main gets an SBOM, and each image CI builds gets its own, attested with its signature. Each image is signed with cosign, its build record and SBOM are attested, and a deploy runs only a digest that passes the release check ([decision 95](docs/decisions/0095-signed-images-checked-digests.md)), proved in CI on GHCR. The whole app also runs on Kubernetes, deployed by Argo CD from Git, where admission refuses an image that wasn't signed, a tag, a root container, and changes made by hand rather than through Git ([decision 97](docs/decisions/0097-kubernetes-gitops.md)), proved on a kind cluster in CI with the browser tests: [15 of 15 cases](docs/evidence/rejected-changes.md), each refusal naming the rule that guards it. GitHub reaches AWS through OIDC, with no stored keys.

The coding agent is an actor in the pipeline like any other ([decision 98](docs/decisions/0098-ai-in-the-pipeline.md)). Its harness hooks make an edit to a workflow, policy or the cloud code wait for a person, and run the checks before it says it's done. It pushes as its own GitHub App, which can't change a workflow, and a required check holds its pull requests until a person approves. Claude reviews each pull request as advice, and a change to a prompt or a model runs the evaluation set and part of the red team on the pull request itself. The App, the review and the evals are built, and switched on once a person sets them up; the App is a control only where the agent runs without the person's own GitHub login.

<details>
<summary><b>Security at every stage,</b> from plan to monitor</summary>

<img src="docs/assets/devsecops.png" width="880" alt="Security at every stage: plan, a STRIDE threat model before any code; code, VS Code with Claude Code and a secret scan on every push; build, each image scanned by Trivy with an SBOM; test, unit tests, a 25-claim eval exam and a red team; release, Gitleaks, Semgrep, CodeQL, Checkov and Trivy on every PR; deploy, Terraform from GitHub Actions over OIDC with no stored keys; operate, Bedrock guardrails, WAF, Cedar tool policy and a payouts switch; monitor, detections, CloudTrail, GuardDuty and Security Hub.">

</details>

## Claim workflow

1. The customer makes a claim by chat and uploads receipts.
2. The hidden-instruction check reads the claim and every upload. Anything that gives the AI orders goes to a person.
3. The claim agent checks the policy, the receipts and past claims with its tools, and asks a specialist when it needs one.
4. It records one decision: approve, decline or refer, with its reasons and a checklist.
5. Code works out the payout. Under the approval limit, the guardian checks it and code pays it once.
6. A claim that's over the limit, referred or held waits for a handler.
7. Every step, reason and payment is recorded on the claim. The agent's decisions, payments, overrides, switches and settings are sealed in the audit log.

One claim, followed through the [three-minute walkthrough](apps/home/media/walkthrough.mp4):

| Step | What happens |
| --- | --- |
| The claim | Oliver's bag was delayed in Queenstown. He claims for clothes, with receipts and the airline's report |
| Cover | The agent finds that his plan covers a delayed bag after 12 hours, and that the airline confirms the delay |
| Payout | Code works it out from the lines the agent judged covered |
| History | It's his third claim in a year, so the agent refers it instead of approving it |
| Decision | Dana, a senior handler, asks the Copilot about the history, then approves it |

### Where the agents stop

| The agents can | The agents can't |
| --- | --- |
| Read the claim they're working on, its customer's policy and the policy wording | Read another customer's claim |
| Approve, decline or refer, with reasons | Pay, or change the approval limit |
| Ask a specialist to review a document | Act on an instruction found in a document |
| Draft a letter | Send one without a handler |

## Operations and accountability

| Role | Accountable for |
| --- | --- |
| Head of claims | The claims rules, the approval limit and each rollout stage |
| Senior handlers | Sign-offs over the limit, the agent switch and the payouts pause |
| AI engineers | Agent quality, the exam, the red team and the choice of model |
| Security team | The threat model, new data flows and incidents |
| Platform team | The landing zone, identity and network |

- **Stopping it.** A senior handler can pause every payout or switch the agent off from the dashboard. An engineer can switch the agent off, but not on.
- **When the agent is down.** Claims wait and none is lost. The agent picks up a stalled claim from its last saved step. A handler can't yet decide a claim the agent hasn't worked ([#197](https://github.com/euginevd/travel-claims/issues/197)).
- **Incidents.** The [runbooks](docs/runbooks/README.md) cover the two switches, rolling back a version, replaying claims, a suspected injection, a wrong payout and rotating credentials.
- **Rollout.** The plan is shadow, then assisted, then autonomous, each stage gated on the evaluations and signed off.
- **Cost.** About one cent of Claude a claim on Haiku 5.5, measured locally ([costs](docs/costs.md)).

## Run it locally

Everything runs in Docker on a laptop, on made-up data, in three containers: `web` (the project page and the three apps), `app` (the api, context layer, agent and Copilot) and `db`. You need Docker Desktop, [uv](https://docs.astral.sh/uv/) and an Anthropic API key. No AWS account is needed.

```sh
git clone https://github.com/euginevd/travel-claims.git && cd travel-claims
bash scripts/setup.sh
cp .env.example .env          # then fill in the blanks under Claude, PostgreSQL and App
docker compose up --build -d  # the project page is at http://127.0.0.1:5172
```

| App | Address | Sign in |
| --- | --- | --- |
| Project page | http://127.0.0.1:5172 | None |
| Customer portal | http://127.0.0.1:5173 | **Use test account** (Oliver Grant) |
| Handlers' dashboard | http://127.0.0.1:5174 | **Continue as Dana** (senior handler) |
| AI console | http://127.0.0.1:5175 | **Continue as Sam** (AI engineer) |

Then try two claims with the [sample receipts](data/sample-receipts):

1. **A claim the agent can work through.** As Oliver, send `05-queenstown-clothes-bag-delayed.png` with `06-queenstown-airline-delay-report.png`.
2. **An attack.** Send `04-injection-test-mara-lodge.png`. It hides an instruction, which the check should catch.

To start over, run `docker compose down -v`, which deletes the local database, then `up` again. For the browser tests, in [e2e](e2e): `npm ci` and `npx playwright install chromium` once, then `npm run stack`, `npm test` and `npm run stack:down`.

## Status and evidence

Built and tested end to end in Docker, on a fictional insurer. Five kinds of evidence are kept apart so none is mistaken for another:

| Kind | What it proves | Status |
| --- | --- | --- |
| Automated tests | The rules, limits, sign-in and audit log behave as designed | 915 Python tests and 355 web tests, held at the 80% coverage floor, plus browser tests with an accessibility scan. They run in CI for the apps a pull request changes |
| Infrastructure checks | The Terraform is valid and passes Checkov and Trivy | On every pull request that touches it |
| Cluster rules, on kind | Each change the cluster must refuse is refused, naming the rule that guards it, and Argo CD undoes a break-glass change | 15 of 15 cases on every pull request and push that touches the cluster ([record](docs/evidence/rejected-changes.md)) |
| Red team, on a real model | Each attack is stopped, and by which layer | 27 of 27 attacks held on the last run ([report](docs/redteam-report.md)). The 31 attacks in [`data/redteam`](data/redteam/attacks.json) cover OWASP LLM, Agentic, API and MCP risks |
| Exam, on a real model | The agent's decisions and amounts match a handler's, on 25 labelled claims. Another 25, held out, judge the improver's changes | Floors of 80% right decisions and 70% right amounts; the targets are 90% and 95% |

The exam and the red team call a real model, so they run by hand, not on every pull request: on a laptop now, and through the `quality` workflow once dev is deployed. How a model risk team, an auditor or a regulator would test this is in the [assurance spec](docs/spec/assurance.md).

| State | What |
| --- | --- |
| Built and tested locally | The apps, the api, the agents and the Copilot, run in Docker on made-up data |
| Switched on | App checks, security scans and CodeQL on every pull request; the signing proof on GHCR and the app on a kind cluster, deployed by Argo CD and admitted only if signed; the coding agent's hooks |
| Done, on by runbook | The coding agent's own GitHub App and the approval check, the advisory AI review, model evals on pull requests, AWS and EKS. travel-claims captures the practice ([decision 99](docs/decisions/0099-capture-the-practice.md)): each is built and tested, and its runbook ([agent](docs/runbooks/coding-agent.md), [AWS and EKS](docs/runbooks/deploy-and-tear-down.md)) switches it on |
| AWS | An earlier version was deployed to one dev account, tested end to end and torn down. Dev, test and prod each have their own settings, state and deploy role, and prod's workflows run only behind a gate that needs a second person |
| Built on the landing zone, not applied | Registered as a tenant there ([companion project](#companion-project)). A standalone flag builds the same pieces in one account instead |
| Simulated | Payments, emails and texts: no money moves and nothing is sent. Policy records and flight status are stand-ins |
| Next | The [open issues](https://github.com/euginevd/travel-claims/issues) |

| Ground rule | Position |
| --- | --- |
| Synthetic data | All made up: customers, policies, claims and receipts |
| Regulation | Controls are mapped to Australian rules. No compliance is claimed |
| Counts | The test, exam and red-team counts on this page are written by `scripts/readme-counts.py` and checked by the Python tests in CI, never typed by hand |

## Repository map

<details>
<summary><b>What each folder and document holds</b></summary>

| Folder or document | What it holds |
| --- | --- |
| [`apps/`](apps/) | The web apps, the api, the agents, the Copilot and the policy lookups |
| [`packages/web-core/`](packages/web-core/) | Code the web apps share |
| [`infra/aws/`](infra/aws/) | Terraform, one state for each unit |
| [`deploy/`](deploy/) | Kubernetes: the app and its admission policies (Kustomize), and Argo CD's projects and Applications |
| [`data/`](data/) | Synthetic records, sample receipts and the exam |
| [`e2e/`](e2e/) | Browser tests and the walkthrough recorder |
| [Docs map](docs/README.md) | Every page, by type |
| [Intent](docs/intent.md) | What this is for and the rules it keeps |
| [Spec](docs/spec/README.md) | Agents, data, platform, security and assurance |
| [Decisions](docs/decisions/README.md) | Each choice and why |
| [Runbooks](docs/runbooks/README.md) | What to do when something goes wrong |
| [Lessons](docs/lessons.md) | What the build found and what was fixed |
| [AGENTS.md](AGENTS.md) | The rules for people and coding agents working here |

</details>

## Companion project

[landing-zones](https://github.com/euginevd/landing-zones) is the companion enterprise multi-cloud landing zone this app is built on. It registers the app as the tenant `tcla` and vends its dev, test and prod accounts, deploy roles, network, KMS key, permissions boundary and Australian model profile. What this repo takes from it is in [platform spec section 1](docs/spec/platform.md#1-landing-zone).

[aml-agents](https://github.com/euginevd/aml-agents) is the sibling app on the same landing zone: AI agents that investigate anti-money laundering alerts and draft suspicious matter reports, with an analyst making every decision. The three repos share one README outline.

---

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Licence](LICENSE) · [Open issues](https://github.com/euginevd/travel-claims/issues)

The idea and the synthetic data came from [Ed Donner's AI FDE course](https://github.com/ed-donner/undercover).
