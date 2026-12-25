# Decisions

One record per decision. Each uses the headings in [template.md](template.md). Older records leave out a heading they never had an answer for. A new one's name is its topic in a word or two. The format is the same in every repo, and [reef-architecture](https://github.com/euginevd/reef-architecture/blob/main/decisions/README.md#records-in-other-repos) explains it.

To change a decision, add a new record, set the old one's status to "Superseded by" and move it to `archive/`. Numbers never change, so "decision 60" anywhere in the repo means record 0060. Most of the first 104 were merged into one record for each topic, and the originals are in the [archive](#archive).

| Record | Decision |
| --- | --- |
| [0101](0101-unfixed-advisories.md) | Advisories with no fix yet: orjson and Pillow |
| [0103](0103-buy-before-build-exception.md) | An exception to "buy before build": the agents are built in-house (draft, not signed) |
| [0105](0105-payments.md) | Payments: the agent decides, and code pays |
| [0106](0106-human-decision.md) | Human decision: handlers decide referrals, disputes and large payouts |
| [0107](0107-claim-agent.md) | Claim agent: remembers only its own records, and is checked before it pays |
| [0108](0108-assistants.md) | Assistants: they suggest, and a person confirms |
| [0109](0109-evaluation.md) | Evaluation: code judges the agent, and a person picks the model |
| [0110](0110-red-team.md) | Red team: attack every agent, and aim at every layer |
| [0111](0111-ai-console.md) | AI console: one place to watch, test, secure and stop the agents |
| [0112](0112-design.md) | Design: one look, and pages that fit the screen |
| [0113](0113-sign-in.md) | Sign-in: customers, handlers and engineers each sign in separately |
| [0114](0114-models-and-receipts.md) | Models and receipts: real claims stay in Australia, and code reads receipts first |
| [0115](0115-agent-access.md) | Agent access: each app has its own identity, and a rule for each tool |
| [0116](0116-hosting.md) | Hosting: one design for AWS, proved on a laptop first |
| [0117](0117-landing-zone.md) | Landing zone: accounts and network come from the platform |
| [0118](0118-network.md) | Network: private on the landing zone, with no way out to the internet |
| [0119](0119-settings-and-rollout.md) | Settings and rollout: every control is written, and a setting turns it on |
| [0120](0120-audit-log.md) | Audit log: every entry is sealed, and any change shows |
| [0121](0121-release-pipeline.md) | Release pipeline: only signed, checked images deploy |
| [0122](0122-way-of-working.md) | Way of working: a reference to copy, built with a coding agent inside limits |

## Archive

These aren't in force any more. Each one keeps its number and says what replaced it, or why it was dropped.

| Record | Decision | Replaced by |
| --- | --- | --- |
| [0001](archive/0001-rebuild-fresh.md) | Rebuild UnderCover fresh | Nothing: the rebuild is finished |
| [0002](archive/0002-local-first.md) | Local first, then AWS | [0116](0116-hosting.md) |
| [0003](archive/0003-model-provider-by-switch.md) | Anthropic API locally, Claude on AWS by switch | [0078](archive/0078-australian-inference-profile.md) |
| [0004](archive/0004-agent-decides-code-pays.md) | The agent decides; code pays | [0105](0105-payments.md) |
| [0005](archive/0005-postgresql-everywhere.md) | PostgreSQL in every environment | [0030](archive/0030-aws-native-serverless.md) |
| [0006](archive/0006-containers-on-eks.md) | Containers on EKS | [0037](archive/0037-one-enterprise-design.md) |
| [0007](archive/0007-approval-limit.md) | Approval limit of $1,000 | [0075](archive/0075-approval-limit-a1000-two-people.md) |
| [0008](archive/0008-free-security-tools.md) | Free security tools in the repo | [0121](0121-release-pipeline.md) |
| [0009](archive/0009-python-3-14.md) | Python 3.14, not 3.15 | [0116](0116-hosting.md) |
| [0010](archive/0010-separate-customers-and-staff.md) | Separate apps and identities for customers and staff | [0113](0113-sign-in.md) |
| [0011](archive/0011-sky-and-sunset.md) | The Sky and sunset design system | [0021](archive/0021-canopy-design-system.md) |
| [0012](archive/0012-separate-ai-engineers.md) | A separate console and identity for AI engineers | [0113](0113-sign-in.md) |
| [0013](archive/0013-serverless-with-supabase.md) | Serverless with Supabase, EKS later | [0030](archive/0030-aws-native-serverless.md) and [0037](archive/0037-one-enterprise-design.md) |
| [0014](archive/0014-deployment-tiers.md) | Deployment tiers | [0037](archive/0037-one-enterprise-design.md) |
| [0015](archive/0015-anthropic-api-in-dev.md) | `MODEL_PROVIDER` switches Claude on AWS; the Anthropic API in `dev` first | [0078](archive/0078-australian-inference-profile.md) |
| [0016](archive/0016-heartbeats-for-stalled-claims.md) | Heartbeats, not a job queue, for stalled claims | [0107](0107-claim-agent.md) |
| [0017](archive/0017-agentcore-scope.md) | AgentCore's scope | [0107](0107-claim-agent.md) |
| [0018](archive/0018-no-gateway-policy-on-payments.md) | No Gateway policy on payments | [0105](0105-payments.md) |
| [0019](archive/0019-judge-is-shown-not-a-gate.md) | The judge runs in the agent service and is shown, never a gate | [0109](0109-evaluation.md) |
| [0020](archive/0020-senior-handlers-dispatch.md) | Senior handlers dispatch the live queue | [0106](0106-human-decision.md) |
| [0021](archive/0021-canopy-design-system.md) | The Canopy design system | [0112](0112-design.md) |
| [0022](archive/0022-one-person-limit-change.md) | A senior handler changes the limits alone, on the record | [0075](archive/0075-approval-limit-a1000-two-people.md) |
| [0023](archive/0023-success-criteria-in-code.md) | Success criteria in code | [0109](0109-evaluation.md) |
| [0024](archive/0024-copilot-confirm-cards.md) | The Copilot acts only on a confirm card, and remembers preferences only | [0108](0108-assistants.md) |
| [0025](archive/0025-disagreements-feed-the-exam.md) | Live disagreements feed the evaluation set, never the held-out set | [0109](0109-evaluation.md) |
| [0026](archive/0026-figures-in-code.md) | Precedents and live figures in code, tracing in the console | [0109](0109-evaluation.md) |
| [0027](archive/0027-tier-names.md) | Tier names | [0037](archive/0037-one-enterprise-design.md) |
| [0028](archive/0028-prototype-profile.md) | Work to the prototype profile | [0122](0122-way-of-working.md) |
| [0029](archive/0029-two-tiers.md) | Two tiers | [0037](archive/0037-one-enterprise-design.md) |
| [0030](archive/0030-aws-native-serverless.md) | AWS-native serverless, close to $0 idle | [0116](0116-hosting.md) |
| [0031](archive/0031-dev-only.md) | One environment, `dev` | [0079](archive/0079-environments-from-the-landing-zone.md) |
| [0032](archive/0032-wide-bootstrap.md) | A wide bootstrap while building, for a prototype only | [0090](archive/0090-narrow-deploy-role.md) |
| [0033](archive/0033-agentcore-identity.md) | Agent identity through AgentCore Identity | [0115](0115-agent-access.md) |
| [0034](archive/0034-gateway-tool-rules.md) | Tool rules, no context URL, and a model-call audit trail | [0115](0115-agent-access.md) |
| [0035](archive/0035-platform-unit.md) | Account-wide settings in their own unit | [0041](archive/0041-consume-the-platform.md) |
| [0036](archive/0036-private-network.md) | A private network by setting | [0118](0118-network.md) |
| [0037](archive/0037-one-enterprise-design.md) | One enterprise design; Docker only for local tests | [0116](0116-hosting.md) |
| [0038](archive/0038-enterprise-gaps.md) | The enterprise gaps closed, each where it belongs | [0119](0119-settings-and-rollout.md) |
| [0039](archive/0039-controls-by-setting.md) | Every control in code, each deployed by a setting | [0119](0119-settings-and-rollout.md) |
| [0040](archive/0040-platform-as-reference.md) | Platform code as reference | [0041](archive/0041-consume-the-platform.md) |
| [0041](archive/0041-consume-the-platform.md) | The workload consumes the platform; it doesn't build it | [0117](0117-landing-zone.md) |
| [0042](archive/0042-review-fixes.md) | Review fixes before the first deploy | Nothing: the fixes are in, and the accepted risk is in the security page |
| [0043](archive/0043-rest-api-with-waf.md) | API Gateway as a REST API with its own WAF | [0118](0118-network.md) |
| [0044](archive/0044-okta-for-staff.md) | Staff sign in with Okta | [0081](archive/0081-entra-id-for-staff.md) |
| [0045](archive/0045-enterprise-settings.md) | Six enterprise patterns, each a setting | [0119](0119-settings-and-rollout.md) |
| [0046](archive/0046-troubleshoot-role.md) | A read-only troubleshoot role in the bootstrap | [0117](0117-landing-zone.md) |
| [0047](archive/0047-security-section.md) | A Security section in the console | [0111](0111-ai-console.md) |
| [0048](archive/0048-textract-and-automated-reasoning.md) | Receipts read by Textract, answers checked by Automated Reasoning | [0114](0114-models-and-receipts.md) |
| [0049](archive/0049-console-leads-with-evals.md) | The console leads with evals | [0111](0111-ai-console.md) |
| [0050](archive/0050-data-automation-option.md) | Bedrock Data Automation as an option | [0114](0114-models-and-receipts.md) |
| [0051](archive/0051-cloudfront-waf.md) | CloudFront WAF on or off, from the platform's Firewall Manager | [0118](0118-network.md) |
| [0052](archive/0052-gates-and-short-docs.md) | Gates by profile, deploy early, one branch per session, short docs | [0122](0122-way-of-working.md) |
| [0053](archive/0053-portal-is-a-conversation.md) | The customer portal is a conversation | [0108](0108-assistants.md) |
| [0054](archive/0054-audit-fixes.md) | Audit fixes: money limits in code, a budget alert, a quality gate | [0105](0105-payments.md) |
| [0055](archive/0055-in-line-with-sdlc-template.md) | Brought back in line with sdlc-template where it moved ahead | Nothing: it was a one-off update from the template |
| [0056](archive/0056-merge-without-asking.md) | A prototype commits, pushes, opens and merges its PR without asking | [0122](0122-way-of-working.md) |
| [0057](archive/0057-dashboard-leads-with-the-agent.md) | The handlers' dashboard leads with the agent, and the agent waits to be switched on | [0112](0112-design.md) |
| [0058](archive/0058-overview-answers-fit-to-run.md) | The console opens on whether the agent is fit to run | [0111](0111-ai-console.md) |
| [0059](archive/0059-ai-control-plane.md) | The console is an AI control plane | [0111](0111-ai-console.md) |
| [0060](archive/0060-audit-log-hash-chain.md) | The audit log is a hash chain | [0120](0120-audit-log.md) |
| [0061](archive/0061-guardian-in-code.md) | A guardian checks the agent's actions in code | [0107](0107-claim-agent.md) |
| [0062](archive/0062-second-audit.md) | Second audit: the limits the first one missed, in code | [0105](0105-payments.md) |
| [0063](archive/0063-compare-picks-the-model.md) | Compare picks the claim agent's model; a person and the exam still decide | [0109](0109-evaluation.md) |
| [0064](archive/0064-red-team-under-secure.md) | The red team sits under Secure, each attack aimed at a layer | [0110](0110-red-team.md) |
| [0065](archive/0065-pages-fit-the-window.md) | Pages fit the window | [0112](0112-design.md) |
| [0066](archive/0066-red-team-every-agent.md) | The red team attacks every agent a customer or handler reaches | [0110](0110-red-team.md) |
| [0067](archive/0067-agent-team-first.md) | The Overview puts the agent team first | [0111](0111-ai-console.md) |
| [0068](archive/0068-test-handler-decides.md) | The demo's test handler keeps the right to decide referrals | [0106](0106-human-decision.md) |
| [0069](archive/0069-daily-budget-cap.md) | The daily budget can be lowered, never raised past A$5 | [0111](0111-ai-console.md) |
| [0070](archive/0070-four-frameworks.md) | Posture covers four frameworks, on the 2026 ids, with no OWASP risk left a gap once the suite has run | [0110](0110-red-team.md) |
| [0071](archive/0071-engineers-can-stop.md) | Engineers can stop the agent and payouts from the console, never start them | [0111](0111-ai-console.md) |
| [0072](archive/0072-queenstown-demo-trip.md) | A recent trip for demo claims | Nothing: the demo trip is described in the data README |
| [0073](archive/0073-scripted-walkthrough.md) | The walkthrough is recorded by a script, from the local stack, with captions and no voice | Nothing: how the video is made is in its own README |
| [0074](archive/0074-internal-referrals-stay-internal.md) | A referral that's internal never drafts a request to the customer | [0106](0106-human-decision.md) |
| [0075](archive/0075-approval-limit-a1000-two-people.md) | Approval limit of A$1,000, changed by two people | [0105](0105-payments.md) |
| [0076](archive/0076-human-decision.md) | A person decides what matters | [0106](0106-human-decision.md) |
| [0077](archive/0077-code-and-frameworks.md) | Python, LangGraph, FastAPI and React | [0116](0116-hosting.md) |
| [0078](archive/0078-australian-inference-profile.md) | Claude through Bedrock's Australian inference profile | [0114](0114-models-and-receipts.md) |
| [0079](archive/0079-environments-from-the-landing-zone.md) | Dev, test and prod from the landing zone | [0117](0117-landing-zone.md) |
| [0080](archive/0080-private-network-by-default.md) | Private network by default | [0118](0118-network.md) |
| [0081](archive/0081-entra-id-for-staff.md) | Staff sign in with Entra ID | [0113](0113-sign-in.md) |
| [0082](archive/0082-standalone-flag.md) | Standalone flag | [0117](0117-landing-zone.md) |
| [0083](archive/0083-rollout-stage.md) | Rollout stage | [0119](0119-settings-and-rollout.md) |
| [0084](archive/0084-logo.md) | Logo | [0112](0112-design.md) |
| [0085](archive/0085-icons.md) | Icons | [0112](0112-design.md) |
| [0086](archive/0086-threat-model-first.md) | Threat model first | [0122](0122-way-of-working.md) |
| [0087](archive/0087-intent-first.md) | Intent first, then the repo | [0122](0122-way-of-working.md) |
| [0088](archive/0088-customer-mfa.md) | MFA for every customer | [0113](0113-sign-in.md) |
| [0089](archive/0089-audit-seals-written-once.md) | Audit seals are written once, and every one is checked | [0120](0120-audit-log.md) |
| [0090](archive/0090-narrow-deploy-role.md) | A deploy role that fits the Terraform | [0117](0117-landing-zone.md) |
| [0091](archive/0091-vended-and-kept.md) | What the app takes from the landing zone, and what it keeps | [0117](0117-landing-zone.md) |
| [0092](archive/0092-australian-dollars.md) | Every amount in Australian dollars, at one fixed rate | [0105](0105-payments.md) |
| [0093](archive/0093-agent-actions-in-audit-log.md) | The agent's decisions and payments are in the audit log | [0120](0120-audit-log.md) |
| [0094](archive/0094-second-reviewer-by-design.md) | A second reviewer is designed, not required here | [0121](0121-release-pipeline.md) |
| [0095](archive/0095-signed-images-checked-digests.md) | Signed images, deployed by a checked digest | [0121](0121-release-pipeline.md) |
| [0096](archive/0096-prod-behind-a-gate.md) | The prod jobs are on, behind a gate | [0121](0121-release-pipeline.md) |
| [0097](archive/0097-kubernetes-gitops.md) | Kubernetes as a second runtime, deployed by Argo CD and admitted only if signed | [0116](0116-hosting.md) |
| [0098](archive/0098-ai-in-the-pipeline.md) | The coding agent in the pipeline: its own identity, guarded edits, and model changes tested | [0122](0122-way-of-working.md) |
| [0099](archive/0099-capture-the-practice.md) | A reference that captures the practice, not a running service | [0122](0122-way-of-working.md) |
| [0100](archive/0100-own-model-profiles.md) | The app makes its own model profiles | [0114](0114-models-and-receipts.md) |
| [0102](archive/0102-alerts-reuse-the-chain-check.md) | The alerts reuse the audit chain check for five minutes | [0120](0120-audit-log.md) |
| [0104](archive/0104-three-containers-on-a-laptop.md) | Three containers on a laptop | [0116](0116-hosting.md) |
