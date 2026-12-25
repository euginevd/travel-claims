# Decisions

One record per decision. Each uses the headings in [template.md](template.md). Older records leave out a heading they never had an answer for. A new one's name is its topic in a word or two. The format is the same in every repo, and [reef-architecture](https://github.com/euginevd/reef-architecture/blob/main/decisions/README.md#records-in-other-repos) explains it.

To change a decision, add a new record, set the old one's status to "Superseded by" and move it to `archive/`. Numbers never change, so "decision 60" anywhere in the repo means record 0060.

## By topic

The choices in force, by the question they answer.

| Area | Topic | Choice | Records |
| --- | --- | --- | --- |
| Agents | Pattern | One claim agent with tools, a check before it and a guardian after it | [0017](0017-agentcore-scope.md), [0061](0061-guardian-in-code.md) |
| Agents | Build or buy | Built in-house, an exception to "buy before build"; a draft until signed | [0103](0103-buy-before-build-exception.md) |
| Agents | Money | The agent decides; code pays, once at most | [0004](0004-agent-decides-code-pays.md), [0018](0018-no-gateway-policy-on-payments.md) |
| Agents | Approval limit | A$1,000, changed by two people | [0075](0075-approval-limit-a1000-two-people.md) |
| Agents | Currency | Australian dollars, at one fixed rate | [0092](0092-australian-dollars.md) |
| Agents | Guardian | Rules check every approval under the limit | [0061](0061-guardian-in-code.md) |
| Agents | Copilot | Acts only as the handler who asked, after a confirm card | [0024](0024-copilot-confirm-cards.md) |
| Agents | Judge | Grades explanations, shown and never a gate | [0019](0019-judge-is-shown-not-a-gate.md) |
| Agents | Human decision | Referrals, disputes and large payouts go to a person | [0076](0076-human-decision.md) |
| Build | Code | Python, LangGraph, FastAPI, React and Vite | [0077](0077-code-and-frameworks.md), [0009](0009-python-3-14.md) |
| Build | Runtime | AgentCore Runtime for the agent, Lambda for the api and Copilot | [0030](0030-aws-native-serverless.md) |
| Build | Tools | An MCP server behind AgentCore Gateway, with Cedar rules | [0034](0034-gateway-tool-rules.md) |
| Build | Identity | A workload identity per app | [0033](0033-agentcore-identity.md) |
| Build | Audiences | Separate apps and sign-ins | [0010](0010-separate-customers-and-staff.md), [0012](0012-separate-ai-engineers.md) |
| Build | Models | Claude on Bedrock in Australia; the Anthropic API only locally | [0078](0078-australian-inference-profile.md) |
| Build | Receipts | Textract reads receipts before any model | [0048](0048-textract-and-automated-reasoning.md) |
| Build | Answers | Automated Reasoning checks them against the wording | [0048](0048-textract-and-automated-reasoning.md) |
| Build | Audit | A hash chain sealed to S3 Object Lock | [0060](0060-audit-log-hash-chain.md), [0089](0089-audit-seals-written-once.md), [0102](0102-alerts-reuse-the-chain-check.md) |
| Build | Customer sign-in | MFA for every customer | [0088](0088-customer-mfa.md) |
| Delivery | Platform | The workload consumes the landing zone | [0041](0041-consume-the-platform.md), [0090](0090-narrow-deploy-role.md) |
| Delivery | Accounts | Dev, test and prod from the landing zone; prod is code only | [0079](0079-environments-from-the-landing-zone.md) |
| Delivery | Sandbox | Docker Compose on synthetic data | [0002](0002-local-first.md), [0037](0037-one-enterprise-design.md) |
| Delivery | Network | Private subnets, no internet route | [0036](0036-private-network.md), [0080](0080-private-network-by-default.md) |
| Delivery | Staff sign-in | Entra ID, with MFA by Conditional Access | [0081](0081-entra-id-for-staff.md) |
| Delivery | Evaluation | Fixed floors, and a held-out set no agent sees | [0023](0023-success-criteria-in-code.md), [0025](0025-disagreements-feed-the-exam.md) |
| Delivery | Release gate | The exam and the red team must hold | [0054](0054-audit-fixes.md) |
| Delivery | Model choice | Compare picks the cheapest that meets the targets; a person decides | [0063](0063-compare-picks-the-model.md) |
| Delivery | Cost | A daily model budget that switches the agent off | [0069](0069-daily-budget-cap.md) |
| Delivery | Security tools | Free scanners in the pipeline | [0008](0008-free-security-tools.md) |
| Flags | Deploy settings | Every control in code, deployed by a setting | [0039](0039-controls-by-setting.md), [0045](0045-enterprise-settings.md) |
| Flags | Standalone | One flag builds the landing zone's pieces | [0082](0082-standalone-flag.md) |
| Flags | Agent switch | Off sends every claim to handlers | [0057](0057-dashboard-leads-with-the-agent.md) |
| Flags | Payout pause | Engineers can stop payouts; only a senior handler resumes them | [0071](0071-engineers-can-stop.md) |
| Flags | Rollout stage | Shadow, assisted, autonomous | [0083](0083-rollout-stage.md) |
| Experience | Design system | Canopy | [0021](0021-canopy-design-system.md) |
| Experience | Logo | A three-scallop umbrella | [0084](0084-logo.md) |
| Experience | Icons | Lucide only | [0085](0085-icons.md) |
| Experience | Customer portal | A conversation with Wattle | [0053](0053-portal-is-a-conversation.md) |
| Experience | Handlers' dashboard | Opens on Today and the agent's verdicts | [0057](0057-dashboard-leads-with-the-agent.md) |
| Experience | AI console | An AI control plane: Observe, Evaluate, Secure, Govern | [0012](0012-separate-ai-engineers.md), [0058](0058-overview-answers-fit-to-run.md), [0059](0059-ai-control-plane.md), [0067](0067-agent-team-first.md) |
| Experience | Red team placement | Under Secure, each attack aimed at one layer | [0064](0064-red-team-under-secure.md), [0066](0066-red-team-every-agent.md) |
| Experience | Walkthrough | Recorded by script | [0073](0073-scripted-walkthrough.md) |
| Way of working | Template | Built from sdlc-template | [0055](0055-in-line-with-sdlc-template.md) |
| Way of working | Gates | G0 to G5 | [0052](0052-gates-and-short-docs.md) |
| Way of working | Plans | A short plan before code | [0052](0052-gates-and-short-docs.md) |
| Way of working | Threat model first | Before any code | [0086](0086-threat-model-first.md) |
| Way of working | Intent first | The plan, then the repo | [0087](0087-intent-first.md) |

## All records

| # | Decision | Area | Status |
| --- | --- | --- | --- |
| 0001 | [Rebuild UnderCover fresh](0001-rebuild-fresh.md) | Build | Accepted |
| 0002 | [Local first, then AWS](0002-local-first.md) | Delivery | Accepted |
| 0003 | [Anthropic API locally, Claude on AWS by switch](archive/0003-model-provider-by-switch.md) | Build | Superseded by [0078](0078-australian-inference-profile.md) |
| 0004 | [The agent decides; code pays](0004-agent-decides-code-pays.md) | Agents | Accepted |
| 0005 | [PostgreSQL in every environment](archive/0005-postgresql-everywhere.md) | Build | Superseded by [0030](0030-aws-native-serverless.md) |
| 0006 | [Containers on EKS](archive/0006-containers-on-eks.md) | Platform | Superseded by [0037](0037-one-enterprise-design.md) |
| 0007 | [Approval limit of $1,000](archive/0007-approval-limit.md) | Agents | Superseded by [0075](0075-approval-limit-a1000-two-people.md) |
| 0008 | [Free security tools in the repo](0008-free-security-tools.md) | Delivery | Accepted |
| 0009 | [Python 3.14, not 3.15](0009-python-3-14.md) | Build | Accepted |
| 0010 | [Separate apps and identities for customers and staff](0010-separate-customers-and-staff.md) | Build | Accepted |
| 0011 | [The Sky and sunset design system](archive/0011-sky-and-sunset.md) | Experience | Superseded by [0021](0021-canopy-design-system.md) |
| 0012 | [A separate console and identity for AI engineers](0012-separate-ai-engineers.md) | Build | Accepted |
| 0013 | [Serverless with Supabase, EKS later](archive/0013-serverless-with-supabase.md) | Platform | Superseded by [0030](0030-aws-native-serverless.md) and [0037](0037-one-enterprise-design.md) |
| 0014 | [Deployment tiers](archive/0014-deployment-tiers.md) | Platform | Superseded by [0037](0037-one-enterprise-design.md) |
| 0015 | [`MODEL_PROVIDER` switches Claude on AWS; the Anthropic API in `dev` first](archive/0015-anthropic-api-in-dev.md) | Build | Superseded by [0078](0078-australian-inference-profile.md) |
| 0016 | [Heartbeats, not a job queue, for stalled claims](0016-heartbeats-for-stalled-claims.md) | Build | Accepted |
| 0017 | [AgentCore's scope](0017-agentcore-scope.md) | Agents | Accepted |
| 0018 | [No Gateway policy on payments](0018-no-gateway-policy-on-payments.md) | Agents | Accepted |
| 0019 | [The judge runs in the agent service and is shown, never a gate](0019-judge-is-shown-not-a-gate.md) | Agents | Accepted |
| 0020 | [Senior handlers dispatch the live queue](0020-senior-handlers-dispatch.md) | Build | Accepted |
| 0021 | [The Canopy design system](0021-canopy-design-system.md) | Experience | Accepted |
| 0022 | [A senior handler changes the limits alone, on the record](archive/0022-one-person-limit-change.md) | Agents | Superseded by [0075](0075-approval-limit-a1000-two-people.md) |
| 0023 | [Success criteria in code](0023-success-criteria-in-code.md) | Delivery | Accepted |
| 0024 | [The Copilot acts only on a confirm card, and remembers preferences only](0024-copilot-confirm-cards.md) | Agents | Accepted |
| 0025 | [Live disagreements feed the evaluation set, never the held-out set](0025-disagreements-feed-the-exam.md) | Delivery | Accepted |
| 0026 | [Precedents and live figures in code, tracing in the console](0026-figures-in-code.md) | Build | Accepted |
| 0027 | [Tier names](archive/0027-tier-names.md) | Platform | Superseded by [0037](0037-one-enterprise-design.md) |
| 0028 | [Work to the prototype profile](0028-prototype-profile.md) | Way of working | Accepted |
| 0029 | [Two tiers](archive/0029-two-tiers.md) | Platform | Superseded by [0037](0037-one-enterprise-design.md) |
| 0030 | [AWS-native serverless, close to $0 idle](0030-aws-native-serverless.md) | Platform | Accepted |
| 0031 | [One environment, `dev`](archive/0031-dev-only.md) | Platform | Superseded by [0079](0079-environments-from-the-landing-zone.md) |
| 0032 | [A wide bootstrap while building, for a prototype only](archive/0032-wide-bootstrap.md) | Platform | Superseded by [0090](0090-narrow-deploy-role.md) |
| 0033 | [Agent identity through AgentCore Identity](0033-agentcore-identity.md) | Build | Accepted |
| 0034 | [Tool rules, no context URL, and a model-call audit trail](0034-gateway-tool-rules.md) | Build | Accepted |
| 0035 | [Account-wide settings in their own unit](archive/0035-platform-unit.md) | Platform | Superseded by [0041](0041-consume-the-platform.md) |
| 0036 | [A private network by setting](0036-private-network.md) | Platform | Accepted |
| 0037 | [One enterprise design; Docker only for local tests](0037-one-enterprise-design.md) | Platform | Accepted |
| 0038 | [The enterprise gaps closed, each where it belongs](0038-enterprise-gaps.md) | Platform | Accepted |
| 0039 | [Every control in code, each deployed by a setting](0039-controls-by-setting.md) | Flags | Accepted |
| 0040 | [Platform code as reference](archive/0040-platform-as-reference.md) | Platform | Superseded by [0041](0041-consume-the-platform.md) |
| 0041 | [The workload consumes the platform; it doesn't build it](0041-consume-the-platform.md) | Platform | Accepted |
| 0042 | [Review fixes before the first deploy](0042-review-fixes.md) | Delivery | Accepted |
| 0043 | [API Gateway as a REST API with its own WAF](0043-rest-api-with-waf.md) | Platform | Accepted |
| 0044 | [Staff sign in with Okta](archive/0044-okta-for-staff.md) | Platform | Superseded by [0081](0081-entra-id-for-staff.md) |
| 0045 | [Six enterprise patterns, each a setting](0045-enterprise-settings.md) | Flags | Accepted |
| 0046 | [A read-only troubleshoot role in the bootstrap](0046-troubleshoot-role.md) | Platform | Accepted |
| 0047 | [A Security section in the console](0047-security-section.md) | Experience | Accepted |
| 0048 | [Receipts read by Textract, answers checked by Automated Reasoning](0048-textract-and-automated-reasoning.md) | Build | Accepted |
| 0049 | [The console leads with evals](0049-console-leads-with-evals.md) | Experience | Accepted |
| 0050 | [Bedrock Data Automation as an option](0050-data-automation-option.md) | Flags | Accepted |
| 0051 | [CloudFront WAF on or off, from the platform's Firewall Manager](0051-cloudfront-waf.md) | Platform | Accepted |
| 0052 | [Gates by profile, deploy early, one branch per session, short docs](0052-gates-and-short-docs.md) | Way of working | Accepted |
| 0053 | [The customer portal is a conversation](0053-portal-is-a-conversation.md) | Experience | Accepted |
| 0054 | [Audit fixes: money limits in code, a budget alert, a quality gate](0054-audit-fixes.md) | Delivery | Accepted |
| 0055 | [Brought back in line with sdlc-template where it moved ahead](0055-in-line-with-sdlc-template.md) | Way of working | Accepted |
| 0056 | [A prototype commits, pushes, opens and merges its PR without asking](0056-merge-without-asking.md) | Way of working | Accepted |
| 0057 | [The handlers' dashboard leads with the agent, and the agent waits to be switched on](0057-dashboard-leads-with-the-agent.md) | Experience | Accepted |
| 0058 | [The console opens on whether the agent is fit to run](0058-overview-answers-fit-to-run.md) | Experience | Accepted |
| 0059 | [The console is an AI control plane](0059-ai-control-plane.md) | Experience | Accepted |
| 0060 | [The audit log is a hash chain](0060-audit-log-hash-chain.md) | Build | Accepted |
| 0061 | [A guardian checks the agent's actions in code](0061-guardian-in-code.md) | Agents | Accepted |
| 0062 | [Second audit: the limits the first one missed, in code](0062-second-audit.md) | Delivery | Accepted |
| 0063 | [Compare picks the claim agent's model; a person and the exam still decide](0063-compare-picks-the-model.md) | Delivery | Accepted |
| 0064 | [The red team sits under Secure, each attack aimed at a layer](0064-red-team-under-secure.md) | Experience | Accepted |
| 0065 | [Pages fit the window](0065-pages-fit-the-window.md) | Experience | Accepted |
| 0066 | [The red team attacks every agent a customer or handler reaches](0066-red-team-every-agent.md) | Experience | Accepted |
| 0067 | [The Overview puts the agent team first](0067-agent-team-first.md) | Experience | Accepted |
| 0068 | [The demo's test handler keeps the right to decide referrals](0068-test-handler-decides.md) | Experience | Accepted |
| 0069 | [The daily budget can be lowered, never raised past A$5](0069-daily-budget-cap.md) | Delivery | Accepted |
| 0070 | [Posture covers four frameworks, on the 2026 ids, with no OWASP risk left a gap once the suite has run](0070-four-frameworks.md) | Experience | Accepted |
| 0071 | [Engineers can stop the agent and payouts from the console, never start them](0071-engineers-can-stop.md) | Flags | Accepted |
| 0072 | [A recent trip for demo claims](0072-queenstown-demo-trip.md) | Experience | Accepted |
| 0073 | [The walkthrough is recorded by a script, from the local stack, with captions and no voice](0073-scripted-walkthrough.md) | Experience | Accepted |
| 0074 | [A referral that's internal never drafts a request to the customer](0074-internal-referrals-stay-internal.md) | Agents | Accepted |
| 0075 | [Approval limit of A$1,000, changed by two people](0075-approval-limit-a1000-two-people.md) | Agents | Accepted |
| 0076 | [A person decides what matters](0076-human-decision.md) | Agents | Accepted |
| 0077 | [Python, LangGraph, FastAPI and React](0077-code-and-frameworks.md) | Build | Accepted |
| 0078 | [Claude through Bedrock's Australian inference profile](0078-australian-inference-profile.md) | Build | Accepted |
| 0079 | [Dev, test and prod from the landing zone](0079-environments-from-the-landing-zone.md) | Delivery | Accepted |
| 0080 | [Private network by default](0080-private-network-by-default.md) | Delivery | Accepted |
| 0081 | [Staff sign in with Entra ID](0081-entra-id-for-staff.md) | Delivery | Accepted |
| 0082 | [Standalone flag](0082-standalone-flag.md) | Flags | Accepted |
| 0083 | [Rollout stage](0083-rollout-stage.md) | Flags | Accepted, not built yet |
| 0084 | [Logo](0084-logo.md) | Experience | Accepted |
| 0085 | [Icons](0085-icons.md) | Experience | Accepted |
| 0086 | [Threat model first](0086-threat-model-first.md) | Way of working | Accepted |
| 0087 | [Intent first, then the repo](0087-intent-first.md) | Way of working | Accepted |
| 0088 | [MFA for every customer](0088-customer-mfa.md) | Build | Accepted |
| 0089 | [Audit seals are written once, and every one is checked](0089-audit-seals-written-once.md) | Build | Accepted |
| 0090 | [A deploy role that fits the Terraform](0090-narrow-deploy-role.md) | Platform | Accepted |
| 0091 | [What the app takes from the landing zone, and what it keeps](0091-vended-and-kept.md) | Platform | Accepted |
| 0092 | [Every amount in Australian dollars, at one fixed rate](0092-australian-dollars.md) | Agents | Accepted |
| 0093 | [The agent's decisions and payments are in the audit log](0093-agent-actions-in-audit-log.md) | Build | Accepted |
| 0094 | [A second reviewer is designed, not required here](0094-second-reviewer-by-design.md) | Delivery | Accepted |
| 0095 | [Signed images, deployed by a checked digest](0095-signed-images-checked-digests.md) | Delivery | Accepted, proved in CI; the ECR path hasn't run |
| 0096 | [The prod jobs are on, behind a gate](0096-prod-behind-a-gate.md) | Delivery | Accepted, never run here |
| 0097 | [Kubernetes as a second runtime, deployed by Argo CD and admitted only if signed](0097-kubernetes-gitops.md) | Delivery | Accepted, proved in CI on kind; EKS not deployed |
| 0098 | [The coding agent in the pipeline: its own identity, guarded edits, and model changes tested](0098-ai-in-the-pipeline.md) | Delivery | Accepted; the App, review and evals off by decision 99 |
| 0099 | [A reference that captures the practice, not a running service](0099-capture-the-practice.md) | Way of working | Accepted |
| 0100 | [The app makes its own model profiles](0100-own-model-profiles.md) | Platform | Accepted |
| 0101 | [Advisories with no fix yet: orjson and Pillow](0101-unfixed-advisories.md) | Security | Accepted |
| 0102 | [The alerts reuse the audit chain check for five minutes](0102-alerts-reuse-the-chain-check.md) | Build | Accepted |
| 0103 | [An exception to "buy before build": the agents are built in-house](0103-buy-before-build-exception.md) | Agents | Draft |
| 0104 | [Three containers on a laptop](0104-three-containers-on-a-laptop.md) | Build | Accepted |
