# Costs

Approximate figures in Australian dollars, from the vendors' US dollar prices at A$1.50 to US$1 (decision 92). Measured spend beats these: check Cost Explorer the day after a deploy (AGENTS.md rule 19).

## Locally (Docker)

1. Claude tokens are the only cost: under a cent a claim on Haiku 5.5 (3 to 6 cents on Sonnet), about 1.5 cents a Copilot question.
2. The judge grades on Claude Haiku, about A$0.003 a claim (A$0.08 for 25). A dispatch of the seeded queue is about A$0.75 to A$1.50.
3. Limits: each improvement round's spending limit (A$0.50 to A$10, in Settings), 25 model calls per claim attempt and 12 per Copilot turn, and the Anthropic Console's spend limit on the key.
4. Similar claims, success criteria, the Live page and feedback are worked out in code and cost nothing.

## On AWS

5. Everything is paid per use or free, except the private network. Budget for `dev`: under A$30 a month, or about A$375 while the private network is up. The bootstrap's `MonthlyBudgetUsd` (default US$20, as AWS Budgets only takes US dollars) emails `BudgetEmail` at 80% spent, 100% forecast and 100% spent.

| Item | Idle | In use | Setting |
|---|---|---|---|
| Default build | about A$1.50 to A$3 a month | plus the rows below | defaults |
| AgentCore Runtime | A$0 | **about A$4.50 to A$9 a day of demo use**: each agent task holds a session open (finding 7) | always on |
| Claude tokens | A$0 | under a cent a claim (Haiku 5.5) | always on |
| ECR images, secrets, logs | about A$0.15 to A$0.30 for images, A$0.60 a secret, cents for logs | the same | always on |
| Agent identity, tool policy, audit logs | A$0 | cents a month | always on |
| Budget alert | A$0 | A$0: an account's first two budgets are free | always on (bootstrap) |
| `quality` workflow | A$0 | about A$0.08 a tiny run with the red team; a whole run is under a cent a claim | by hand only |
| Receipts (Textract) | A$0 | about A$0.015 a page | default |
| Output guardrail, Automated Reasoning | A$0 | cents a day | always on |
| Private network: DSQL endpoint | about A$23 to A$30 a month | the same | `NETWORK_MODE=private` (off) |
| Private network: VPC and endpoints | the platform's, about A$225 to A$300 a month | the same | `NETWORK_MODE=private` (off) |
| API Gateway and its WAF | about A$15 a month | plus A$5.25 and A$0.90 per million requests | `API_GATEWAY` (off) |
| Online evaluations | A$0 | cents a day at 10% | `EVALUATION_SAMPLING` (0, off) |
| Platform KMS key, domain, malware scan, log masking | A$0.75 a month for a hosted zone | about A$0.045 per 10,000 key requests, A$0.90 per GB scanned, A$0.18 per GB of logs masked | each off unless set |
| CloudFront WAF | A$0 | the platform's | `CLOUDFRONT_WAF` (off) |

6. The platform team pays for its shared controls, so they aren't in this bill: Firewall Manager, Shield Advanced, GuardDuty, Security Hub, Config, CloudTrail, KMS keys, backups, Transaction Search and Control Tower.
7. Each PR that changes `infra/aws/` gets an Infracost comment. It warns above `MONTHLY_COST_LIMIT` but excludes usage such as tokens and data transfer.

8. Audit seals (S3 with Object Lock, decisions 60 and 89): a few kilobytes a day; well under A$0.015 a month.
9. The agent switch left on holds one AgentCore Runtime session open around the clock while it watches the queue, on top of each claim worked. Not yet measured: check Cost Explorer after a day with it on (rule 19), and switch it off after a demo.
