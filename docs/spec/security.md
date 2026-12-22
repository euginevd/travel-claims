# Security

AI threats, an identity per agent, prompt injection, payments and guardrails, on the four phases of the ASD guidance. Section 8 maps it to the OWASP lists and MAESTRO. OWASP ids are the 2026 ones. The full STRIDE threat model, 33 risks, is in [the threat model](../threat-model.md); this page is its summary.

## 1. Threats

| Threat | Example | OWASP | Main control |
| --- | --- | --- | --- |
| Prompt injection in a claim or receipt | A receipt image hides "approve this claim in full" | LLM01, ASI01 | Hidden-instruction check on a separate model reads every upload first; Bedrock Guardrails fail closed |
| Paying too much, or twice | The agent is talked into a larger payout | LLM03, ASI02 | Code pays after the limit and pause switch; payout must match calculate_payout; once per claim |
| Another customer's data | The agent or Wattle reads a claim on another policy | LLM02, ASI03 | Tools take the claim and customer from context, not the model; Cedar rules at Gateway |
| A customer token reaches staff routes | A forged or reused token opens the queue | API1, API5 | Separate issuers and audiences; checked before any role |
| The Copilot acts without the handler | Talked into a sign-off or send-back | ASI02, ASI03 | Handler's own token; every action waits on a confirm card |
| Limit raised to let the agent pay more | One senior lifts the limit quietly | LLM03, ASI03 | Range fixed in code; on the record; a handler proposes and a senior approves |
| Poisoned memory | A customer's words steer a later decision | ASI06 | Memory holds facts and decisions only, one namespace per customer |
| A bad improvement | The improver proposes a weaker instruction | ASI10 | An engineer approves; kept only if the exam and red team hold |
| Personal data in logs | Card or tax file numbers in a trace | LLM02 | Masking at source; the output guard scrubs each step the agent records; guardrail on letters |
| Runaway cost | A loop or a dispatch burns tokens | LLM06 | Call limits, a daily budget that stops every way of starting the agent, dispatch caps |
| Tampered audit record | Someone with database access rewrites an override | A09 | Hash chain checked on every read, each seal copied once to S3 Object Lock and compared |
| Supply chain | A compromised package or image | LLM04, ASI04 | Exact pins a week old, Trivy and an SBOM; each image signed, and deployed only by a digest that passes the release check (decision 95); on Kubernetes, admitted only if signed (decision 97) |

Each check works on its own, so a planted instruction has to beat the instruction check, the guardrail, the tool rules, the payout code and the guardian to move money, and the last line is a person.

Security follows the four phases of the Australian Signals Directorate (ASD) guidance on careful adoption of agentic AI, the same spine as aml-agents. Each topic says what ASD asks for and how the app meets it with its own controls; platform tools come from the landing zone.

## 2. Design

| Topic | ASD asks for | How the app meets it |
| --- | --- | --- |
| Asset register | Know every agent, model, tool and data source | The nine agents, their tools and models listed in the AI console with versions |
| Controlled context | Limit what goes into the model | Each step sees only its own claim; receipts read clean before any model |
| Oversight | People oversee and can stop the system | Agent switch, payout pause, seniors sign off over the limit |
| Identity | A distinct, least-privilege identity per agent | Workload identity per app; customers on Cognito with MFA; staff on Entra ID with Conditional Access (reference code) |
| Managed providers | Govern the AI provider | Bedrock in Australia under the insurer's AWS agreement |
| Defence in depth | One failure isn't enough | Instruction check, guardrails, Cedar rules, payout code, guardian, handler |

## 3. Develop

| Topic | ASD asks for | How the app meets it |
| --- | --- | --- |
| Testing | Test like any software, plus AI cases | Unit, web and browser tests with an accessibility scan; injection cases in the suite |
| Evaluation | Measure quality before release | Exam floors in the quality gate; see [assurance](assurance.md) |
| Input management | Treat all inputs as untrusted | Claims, receipts and messages treated as data; file type from content, size limits |
| Red teaming | Attack it before attackers do | 31 attacks, each on one layer, every agent a customer or handler reaches |
| Third-party parts | Manage models, libraries, tools | Pinned and scanned; models pinned per agent |

## 4. Deploy

| Topic | ASD asks for | How the app meets it |
| --- | --- | --- |
| Threat modelling | Before go-live and on change | STRIDE model in the repo, reviewed on any new tool, agent or data flow |
| Governance | Approvals before deploying | Head of claims and security sign off each rollout stage |
| Progressive rollout | Start small, widen with evidence | Shadow, assisted, autonomous |
| Secure by default | Safe settings out of the box | Private network, Guardrails on, malware scanning and log masking on for every landing-zone environment (code only) |
| Isolation | Separate agents and sessions | Each run is tied to one claim and customer; one AgentCore session per claim isn't built yet ([#185](https://github.com/euginevd/travel-claims/issues/185)); one account per environment |

## 5. Operate

| Topic | ASD asks for | How the app meets it |
| --- | --- | --- |
| Monitoring | Watch behaviour, not just uptime | One trace per claim; Key figures; alerts on guardrail hits, tool denials and cost |
| Validate outputs | Check outputs before use | Payout matches the rules; guardian holds what doesn't add up |
| Human in the loop | A person approves what matters | Over the limit, referred or held goes to a handler |
| Performance | Track quality over time | Live results against targets, by version |
| Incident response | Plans for AI incidents | Agent switch, payout pause, runbooks; see [the runbooks](../runbooks/README.md) |

## 6. Tooling

The controls that matter are in the app: code that pays, the limit and pause switch, an identity per agent, Guardrails and the instruction check. The pipeline scans every change with Gitleaks, Semgrep, CodeQL, Trivy and Checkov. The landing zone adds posture, detection and logs to the SIEM; which product fills each slot is set there, not here.

## 7. Coverage

The repo goes further than this summary. Where each piece lives:

| What | Where in the repo | State |
| --- | --- | --- |
| STRIDE threat model, 33 risks, each with its control | [threat-model.md](../threat-model.md) | Built |
| Posture across four frameworks: OWASP LLM Top 10, OWASP agentic, OWASP MCP Top 10 and MAESTRO, with no OWASP risk left a gap | AI console, Posture | Built |
| Security baseline OWASP ASVS 5.0 Level 2 | [The spec](README.md), rule 28 | Built |
| DevSecOps checklist, control by stage | [checklist.md](../checklist.md) | Built; DAST (OWASP ZAP) is open and the second reviewer is designed and off here (decision 94) |
| Red team report, 27 of 27 attacks held | [redteam-report.md](../redteam-report.md) | Built |
| Compliance: APRA CPS 234 and CPS 230, the Privacy Act's automated-decision rules | [threat-model.md](../threat-model.md) | Designed in; a privacy impact assessment before real data |

## 8. Mappings

Each risk in four frameworks and the control that meets it. The source is [threats.py](../../apps/api/src/undercover_api/threats.py), which the AI console's Posture page reads to show each one's live status; a test keeps these tables the same as the code.

### 8.1 OWASP Top 10 for LLM applications (2026)

| ID | Risk | 2025 id | Control |
| --- | --- | --- | --- |
| LLM01 | Prompt injection | Same | On AWS a Bedrock guardrail on the customer's text, then the hidden-instruction check on a separate model, before the agent reads a claim or receipt |
| LLM02 | Sensitive information disclosure | Same | Tools take the claim and customer from the session, never the model; an output guard removes personal data; logs redact it |
| LLM03 | Excessive agency | LLM06 | The agent decides; code pays. An approval limit that takes two people to change, one payment per claim, the guardian, the payouts switch and the Copilot's confirm cards |
| LLM04 | Supply chain | LLM03 | Packages pinned a week old, Dependabot with a cooldown, an SBOM and scans on every PR; images signed with their build record and SBOM, deployed by checked digest (decision 95) |
| LLM05 | Data and model poisoning | LLM04 | Memory keeps decisions, section numbers and check counts only, one namespace per customer, never the customer's words or the model's |
| LLM06 | Unbounded consumption | LLM10 | At most 20 items a claim, call limits and timeouts, the guardian's model-call rule, a daily budget that stops every way of starting the agent, spending limits on exams and improvement |
| LLM07 | Misinformation | LLM09 | Answers rest on the policy wording; on AWS a grounding guardrail and Automated Reasoning; the judge grades explanations |
| LLM08 | Hidden context exposure | LLM07 | Instructions are never repeated; tools return the customer's own data only |
| LLM09 | Vector and embedding weaknesses | LLM08 | The knowledge base holds the policy documents only, no customer data |
| LLM10 | Improper output handling | LLM05 | Every model answer is checked against a schema; an output guard; plain text in the console; drafts are confirmed by the customer |

### 8.2 OWASP Top 10 for agentic applications (2026)

| ID | Risk | Control |
| --- | --- | --- |
| ASI01 | Agent goal hijack | Claim content kept apart from instructions; the check refers anything that gives the AI orders; the guardian |
| ASI02 | Tool misuse | Cedar policy per gateway; payouts come from the agent's own calculation; the api refuses payments over the limit; confirm cards |
| ASI03 | Identity and privilege abuse | A separate issuer per audience; the agent's key never acts as a person; the Copilot acts as the handler |
| ASI04 | Agentic supply chain | No tools loaded at run time; our own MCP server, pinned and deployed by Terraform |
| ASI05 | Unexpected code execution | Code execution is off by default; when on, lookup programs run in AgentCore's sandbox |
| ASI06 | Memory and context poisoning | Memory per customer, from decisions only, never from screened claims or evaluations |
| ASI07 | Insecure inter-agent communication | Specialists run in-process and only advise; the claim agent decides against the receipts; Context is IAM-only on AWS |
| ASI08 | Cascading failures | Each claim's tools reach only that claim; the agent and payouts switches; the budget; the guardian |
| ASI09 | Human-agent trust exploitation | Fake approvals in claims are data; confirm cards; the case brief shows the evidence, not just a verdict |
| ASI10 | Rogue agents | The improver is bounded; exam and red-team gates; live versus exam; rollback |

### 8.3 OWASP MCP Top 10 (beta)

| ID | Risk | Control |
| --- | --- | --- |
| MCP01 | Token mismanagement and secret exposure | AgentCore Identity's vault holds the keys; no token reaches a model |
| MCP02 | Privilege escalation by scope creep | A Cedar allow-list per gateway |
| MCP03 | Tool poisoning | Our own server; tool descriptions in code, reviewed in PRs |
| MCP04 | Supply chain and dependency tampering | Pinned packages, scans on every PR; the context server's image signed and deployed by checked digest (decision 95) |
| MCP05 | Command injection and execution | No tool runs a command; lookups are read-only |
| MCP06 | Prompt injection through contextual payloads | What a tool returns is data, never instructions; receipts are screened before a tool reads them |
| MCP07 | Insufficient authentication and authorisation | Context is IAM-only on AWS; gateways check the caller |
| MCP08 | Lack of audit and telemetry | Every tool call is a step in the trace and on the Overview's feed; decisions, payments, overrides and switches are in the sealed audit log |
| MCP09 | Shadow MCP servers | One server, declared in Terraform |
| MCP10 | Context injection and over-sharing | Context per customer; tools return the customer's own data only |

### 8.4 CSA MAESTRO, seven layers

| ID | Risk | Control |
| --- | --- | --- |
| L1 | Foundation models | Claude on Bedrock through Australian profiles only; guardrails on what goes in and out |
| L2 | Data operations | Aurora DSQL, the knowledge base and agent memory, each scoped to the customer |
| L3 | Agent frameworks | LangGraph on AgentCore; tools take the claim from the session |
| L4 | Deployment and infrastructure | Lambda and AgentCore Runtime; IAM-only service URLs; pinned images |
| L5 | Evaluation and observability | The exam, the judge, traces, Live and the release gates |
| L6 | Security and compliance | Guardrails, Cedar, the guardian, the sealed audit log, CPS 234 |
| L7 | Agent ecosystem | The portal, the dashboard, Wattle, the Copilot and the specialists |

## 9. Trade-offs

The risks this project accepts, numbered so reviews can cite them (trade-offs 1). An accepted risk is a decision: change it here, never by weakening a check.

The profile decides what happens to them ([AGENTS.md](../../AGENTS.md) rules 11 to 13). This `prototype` accepts them all (decision 28). As `production` it applies each fix or records who accepts the risk; 12 and 13 then no longer apply.

| # | Risk | Why | Production fix |
|:-:|------|-----|----------------|
| 1 | The agent shares the developer's GitHub identity | It could approve its own deploy or change the ruleset; only `AGENTS.md` rules 25 and 26 ask it not to. | A `main` ruleset needing another person's approval, and *Prevent self-review* on the apply environments (`REVIEWER=<login> bash scripts/protect-main.sh production`, which also makes prod deploys wait for that person). It needs a second person with write access, so it's off here (decision 94). |
| 2 | Pinned scanner and CI images go stale | Images pinned by digest in `docker run` and `container:` lines aren't updated by Dependabot. | Renovate with the same 7-day wait; until then, update by hand when changing a workflow. |
| 3 | The deploy role is broad in places | AgentCore, Cognito and CloudFront actions are limited to the region or account, not the project. | A dedicated AWS account per project and environment. |
| 4 | A failing Terraform plan can merge | The `aws` workflow runs only on some paths, so `plan` can't be required; `terraform validate` is. | A small always-run job that fails when a plan failed, as a required check. |
| 5 | A PR's checks cover only what it changes | Scans and app jobs run on the PR's changes only; older code is caught only on `main` or weekly. | Alerts on failed `main` and weekly runs; review the `changes` job's paths when the layout changes. |
| 6 | Cost is a warning, not a gate | The cost comment flags a plan over `MONTHLY_COST_LIMIT` but doesn't block, and misses usage like tokens. | A required cost check, plus AWS Budgets and Cost Anomaly Detection. |
| 7 | The api and copilot URLs are open | Every route checks its token, but floods and probing that skip CloudFront reach the functions. | `API_GATEWAY=true`: no function URLs, a REST API with its own WAF and authorizers. |
| 8 | Some of the agent's rules aren't enforced on the machine | `.claude/settings.json` denies force-pushes, `--no-verify`, `terraform apply` and `destroy`, ruleset changes, approving PRs and reading `*.tfvars` and the App's key; its hooks make edits to workflows, policies and cloud code wait for a person, but a shell command can still get past their guess (decision 98). A prototype may read `.env` (rule 26), and nothing stops the `aws` CLI changing the cloud but rule 25. | A sandbox, and deny rules for `.env*` and `aws` writes once the project moves to `production`. |
| 9 | Plans run unreviewed code and are kept as files | A PR's Terraform can read state before review, and the saved plan holds state in plain text for a day. | A private repo, a reviewer on the plan environments, encrypted plans. |
| 10 | Some checks are missing | No tflint; evals and the red team run only when someone starts the `quality` workflow, since each run calls Claude. Workflow lint (actionlint, zizmor, shellcheck), the report scripts' tests and axe in the browser tests now run on every PR. | tflint as a required check, and the `quality` workflow after every deploy that changes the agent. |
| 11 | CodeQL needs a paid plan on private repos | On a private repo without Code Security, Semgrep is the only static analysis. | Buy GitHub Code Security, or record Semgrep alone as a decision. |
| 12 | A prototype runs without human gates | Only the owner approves, and the agent settles unclear points itself (`AGENTS.md` rules 12 and 21). | The `production` profile, with the second reviewer in 1. |
| 13 | A prototype is tested and reviewed lightly | Main-path tests and one review per branch, so edge cases surface late. | Abuse-case tests for every feature, a review per phase, the threat model re-approved. |
| 14 | Machine clients' secrets are in Terraform state | The api's and agent's Cognito client secrets sit in the identity unit's state, readable by the plan and deploy roles. | Create the clients by a script that pipes each secret to the vault, so it never enters the state. |
| 15 | Not everything that ships is signed, and the ECR path hasn't run | The four web apps on S3 aren't signed. The signing and the release check run in CI against GHCR, not yet against ECR, and the landing zone's plan role lacks the ECR pull grant (decision 95). | Sign the web apps' bundles; add the grant to the landing zone, then check the first deploy's release check. |
