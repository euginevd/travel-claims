# Platform

The AWS build on the vended accounts: what the landing zone gives, the services, the apps and sign-in, environments, the pipeline and the repo layout.

Claims come in through the apps, the api starts the claim agent on AgentCore, the agent reaches tools only through Gateway, and model calls go only to Bedrock in Australia over a private endpoint. Code pays.

## 1. Landing zone

| Vended by landing-zones | Used for | In repo today |
| --- | --- | --- |
| Dev, test and prod accounts | One account per environment | Built as code: registered as the tenant `tcla`, and nothing is applied |
| GitHub deploy and plan roles over OIDC, state bucket | The pipeline | Read from the GitHub environment's variables |
| VPC with private subnets, VPC endpoints | Functions, the agent and the database's endpoint | Read from the GitHub environment's variables |
| KMS key, permissions boundary | Encryption; the most any of the app's roles may do | The key found by its alias, the boundary from the environment's variables |
| Bedrock invocation logging | Model calls | The logging setting is the landing zone's; the app makes its own profile per model (decision 100) |
| WAF for CloudFront, backups, Access Analyzer | Platform controls | Expected from the platform |
| Entra ID for staff | Handlers and engineers | Reference code, off: `STAFF_SIGN_IN=entra` moves the pools to it; the apps' redirect to the sign-in page isn't built |
| The team's GitHub repo | travel-claims itself | Built as code, in the same tenant |

One shared module, `infra/aws/_vended`, looks all of this up for every unit, and stops the plan by name when a piece is missing. With the repository variable `STANDALONE=true` the same module uses this repo's own bootstrap and settings instead, for an account with no landing zone. Test and prod can't be standalone.

The app keeps its own AgentCore gateways, memory and identities (decision 91). The landing zone doesn't yet allow everything the app uses (services, key policy and network endpoints), so a deploy there would fail today: [landing-zones #273](https://github.com/euginevd/landing-zones/issues/273).

## 2. Services

| Need | Service | How it's used |
| --- | --- | --- |
| Agent runtime | AgentCore Runtime | The claim agent, accepting only the api's machine token; one session per claim isn't built yet ([#185](https://github.com/euginevd/travel-claims/issues/185)) |
| Tools | AgentCore Gateway with Cedar rules | Policy lookups behind one front door; each caller only its own tools |
| Identity | AgentCore Identity | Workload identity per app; secrets in the token vault |
| Memory | AgentCore Memory | One namespace per customer, no extraction |
| Models | Bedrock, Australian inference profile | Claude, pinned per agent |
| Guardrails | Bedrock Guardrails, Automated Reasoning | Customer text screened; answers checked against the wording; letters filtered |
| Receipts | Textract, S3 with GuardDuty malware scanning | Receipts to text before any model; uploads scanned |
| api and Copilot | Lambda behind API Gateway with its own WAF | Every token checked before the code runs |
| Data | Aurora DSQL, DynamoDB | Claims and payouts; agent progress |
| Audit | Hash chain in the database, each seal copied once to S3 Object Lock | Tamper evidence |
| Web | S3 and CloudFront with WAF | The four sites |
| Observability | CloudWatch, CloudTrail, model invocation logs | One trace per claim; logs 30 days, masked |

## 3. Apps

| App | For | Sign-in |
| --- | --- | --- |
| Customer portal | Customers | Amazon Cognito customer pool, its own issuer and audience: sign up with email and password; MFA required from day one, by adding the setup key the portal shows to an authenticator app such as Google Authenticator |
| Handlers' dashboard | Claims handlers | Entra ID through the landing zone; MFA enforced by Conditional Access, outside the app's code |
| AI console | AI engineers | Entra ID through the landing zone, a separate audience; MFA enforced by Conditional Access, outside the app's code |
| Project page | Visitors | None, static |
| api, agent, Copilot | Services | Machine tokens from AgentCore Identity |

A customer's token fails the staff api's signature and audience checks before any role check, so one bug can't expose the queue or payouts. Locally a stand-in issues tokens of the same shape.

## 4. Environments

| Environment | Where | Data | Purpose |
| --- | --- | --- | --- |
| Sandbox | Local Docker | Synthetic | Build and try everything at no cost; the Anthropic API with synthetic data only |
| Dev | travel-claims-dev | Synthetic | Every merge, tested end to end |
| Test | travel-claims-test | Synthetic | Full exam and red team; scores gate prod |
| Prod | travel-claims-prod | Real claims; code only in this repo | Shadow, assisted, autonomous |

The same Terraform serves all three AWS accounts, each with its own settings file (`infra/aws/_settings/`), state and deploy role. The private network and the vended key are always on there, and so are malware scanning, log masking and API Gateway. Prod differs from test in three ways: no shared test accounts, WAF on the sites, and data that can't be deleted by a plan (audit seals are locked for seven years).

## 5. Pipeline

GitHub Actions, with the landing zone's deploy role per account:

1. Pull request: lint, types, unit and web tests, Gitleaks, Semgrep, CodeQL, Trivy, Checkov, Terraform plan.
2. Quality gate: the exam against the floors and the red team; any drop fails.
3. Merge: build images with an SBOM, scan them, push to ECR; a separate job signs each and attests its build record and SBOM (decision 95).
4. Deploy to dev, then test with the full exam and red team.
5. Prod: behind the prod gate, which needs a second person to approve (decision 96); never run in this repo. In an insurer it raises a change record, waits for approval, and starts in shadow.

Each deploy runs only the digests that pass the release check (`scripts/verify-release.sh`): signed by the sign workflow on main, at the commit they were built from, with their build record and SBOM, and not revoked.

Kubernetes is a second runtime (decision 97): the app as Kustomize in `deploy/k8s`, deployed by Argo CD from Git. The namespace admits only images signed by the sign workflow, by digest and hardened, and changes only through Git or break-glass. It's proved on a kind cluster in CI. On AWS, the EKS unit (`infra/aws/kubernetes`) runs the backend on Auto Mode, with Pod Identity roles for the api, the agent and the Copilot and the web apps left on CloudFront; it's built but off.

The workflows are apps, images, sign, supply-chain, kubernetes, aws, quality, promote, security, codeql, agent-approval, ai-review and model-evals. The ones that deploy (images, aws and promote) do nothing until the repository variable `PROJECT_NAME` is set, and it isn't. `promote` takes a release through test, the whole exam and the red team, then prod. Its prod jobs run only past the prod gate, which needs a reviewer who can't approve their own release (decision 96), and nothing else can name prod. `supply-chain` proves the signing and the release check on GHCR, with no AWS; `kubernetes` proves the app on kind, deployed by Argo CD and admitted only if signed.

The coding agent is held to the pipeline like any other actor (decision 98). `agent-approval`, a required check, holds a pull request its GitHub App opened or pushed to until a person approves the latest commit; the App has no workflows permission, so it can't change that check. `ai-review` posts Claude's advisory review on each pull request, with no pull request code run beside the key. `model-evals` runs the tiny evaluation set and six red-team attacks on a pull request that changes a prompt or a model, in an environment a person approves each run of. Its hooks (`.claude/hooks/`) make edits to the workflows, policies and cloud code wait for a person, and run the fast checks before it stops.

## 6. Repo

```text
travel-claims/
  README.md  AGENTS.md  SECURITY.md  pyproject.toml
  apps/
    portal/  dashboard/  console/  home/   the web apps (React, Vite)
    api/                                   claims, decisions, payments (FastAPI)
    agent/                                 the claim agent and its team (LangGraph)
    copilot/                               the handlers' Copilot
    context/                               policy lookups (MCP server)
  packages/web-core/                       shared web code
  data/                                    synthetic records, receipts, exam sets
  infra/aws/                               Terraform units, one state per environment
  deploy/                                  Kubernetes (Kustomize) and Argo CD (decision 97)
  e2e/                                     browser tests and the walkthrough recorder
  docs/                                    intent, decisions, spec, runbooks
  .github/workflows/
```

## 7. Limits

| Limit | Value |
| --- | --- |
| Approval limit | A$1,000; range A$100 to A$5,000; a handler proposes, a senior approves |
| Claims worked at once | Set by a senior handler |
| Daily model budget | Lowered freely, never raised past the cap |
| Agent stall | Handed back after 90 seconds |
| Upload size | 5 MB |

## 8. How a claim moves

The design with every setting on, as an insurer would run it. The lettered badges are the steps below, and the numbered ones the controls. The diagram still shows Okta as the company's sign-in; it's Entra ID now (decision 81).

![UnderCover on AWS: customers, handlers and AI engineers sign in through Cognito and reach their apps through CloudFront and WAF; API Gateway checks each token before the api and copilot Lambdas in the platform's private subnets; the claim agent runs on AgentCore Runtime and reaches its tools only through Gateway under Cedar policy, with Claude, guardrails and the knowledge base on Bedrock; data in Aurora DSQL, S3, DynamoDB and AgentCore Memory; the platform team provides identity, network, logging, detection, backup and keys.](../assets/aws-architecture.png)

| Step | What happens |
|:-:|---|
| A1 | The customer signs in to the customers' pool. |
| A2 | The portal loads through CloudFront and WAF; API Gateway checks the token. |
| A3 | The api checks it again, saves the claim in Aurora DSQL and the receipt in S3. |
| A4 | The api gets a machine token from AgentCore Identity. |
| A5 | The agent screens the text with a guardrail, then Claude works the claim. |
| A6 | It reaches the policy tools only through Gateway, under Cedar policy. |
| A7 | It keeps each customer's history apart in AgentCore Memory. |
| A8 | It records its decision with its own token; the api checks limits and pays. Code pays, not the model. |
| B1 | The handler signs in through the company's identity provider. |
| B2 | The dashboard calls the api and the copilot through API Gateway. |
| B3 | The copilot checks the handler with the api, then searches through the staff Gateway with the handler's token. |
| B4 | Any action waits for the handler to confirm. |
| C1 | The AI engineer signs in to the engineers' pool and opens the console. |
| C2 | Evaluations, improvement and the red team run on the same agent; AgentCore Evaluations scores live sessions. |

### 8.1 Key controls

1. Every call carries a token: API Gateway's WAF and authorizer check it, and the api checks it again.
2. Compute has no public URLs. AWS is reached through VPC endpoints; other egress is inspected by the platform.
3. The agent reaches tools only through Gateway, under Cedar policy; the staff Gateway takes the handler's own token.
4. A separate model checks each claim for hidden instructions, and Textract turns receipts into fields. Guardrails screen customer text, check answers for grounding (with Automated Reasoning) and letters for personal data.
5. The model decides; code checks limits and pays. Large payouts wait for a handler, and payouts can be paused.
6. Every model call is logged and every claim traced. Live sessions are scored, memory is kept per customer, and logs are masked.
7. Machine clients get short-lived tokens from AgentCore Identity. Each function and the agent has its own role inside a permissions boundary.
8. Code the agent writes runs in a sandbox that reaches VPC endpoints only.
9. Each audience has its own Cognito pool; staff sign in through the company's identity provider.
10. Data is encrypted with the platform's key and backed up by the platform. Uploads are scanned for malware, and the api uses its own database role.

## 9. Settings

On the landing zone, each environment's settings are in `infra/aws/_settings/<environment>.json`, reviewed like any code. The table is for a standalone account: a setting in `.env` decides whether each piece is deployed, and the defaults keep cost down. The diagram shows the recommended settings. Costs in full: [costs.md](../costs.md).

| Setting | Default | Recommended | What it adds | Cost |
|---|---|---|---|---|
| `NETWORK_MODE` | `public` | `private` | Private subnets and VPC endpoints | ~A$250–330/month |
| `API_GATEWAY` | `false` | `true` | A REST API with its own WAF; no function URLs | ~A$5.25/million requests + ~A$15/month |
| `EVALUATION_SAMPLING` | `0` | `10` | Live sessions scored by judges | Cents a day |
| `CLOUDFRONT_WAF` | `off` | `on` | The platform's Firewall Manager WAF policy on the four sites | The platform's |
| `ENCRYPTION_KEYS` | `aws` | `platform` | The platform's KMS key on data, settings and logs | ~A$0.045 per 10,000 requests |
| `DOMAIN_NAME` | Empty | The company's domain | Sites on the company's names, with certificates | ~A$0.75/month |
| `MALWARE_SCANNING` | `false` | `true` | Every receipt scanned; only clean ones read | ~A$0.90/GB |
| `LOG_MASKING` | `false` | `true` | Personal data and secrets masked in logs | ~A$0.18/GB |
| `DATABASE_APP_ROLE` | `false` | `true` | Requests served by a role that can't change the schema | Free |

With the defaults, CloudFront calls the function URLs and the api checks every token itself. Staff use their own pool, since the company sign-in (B1) is reference code that isn't switched on.

### 9.1 What the platform publishes

A standalone account reads these when a setting needs one. On the landing zone the first two and the key are vended instead (section 1):

| From the platform | Used for |
|---|---|
| Pipeline roles and state bucket (`bootstrap.yaml` stands in) | Every deploy |
| VPC, endpoints and egress: `/platform/network/vpc-id`, `/platform/network/private-subnet-ids` | `NETWORK_MODE=private` |
| A backup policy on the tag `Backup=daily` | DSQL, both DynamoDB tables, the receipts bucket |
| A KMS data key: `/platform/kms/data-key-arn` | `ENCRYPTION_KEYS=platform` |
| A Route 53 zone delegated to this account | `DOMAIN_NAME` |
| CloudWatch Transaction Search | Traces and live evaluations |
| A Firewall Manager CloudFront policy on the tag `FirewallManager=cloudfront-waf`, ID at `/platform/waf/cloudfront-policy-id`; Shield Advanced | `CLOUDFRONT_WAF=on` |
| API Gateway's logging role, one per account | `API_GATEWAY=true` access logs |
| Microsoft Entra ID, with an enterprise application for staff and its Conditional Access policy | `STAFF_SIGN_IN=entra` (reference only) |

## 10. At scale

This is a stretch test on purpose. UnderCover gets about 40,000 claims a year, or about 110 a day, so 250,000 a day is far more than it would ever see (*proposed*).

The sandbox works about 25 claims a day. This section works out what changes at 250,000 a day, ten thousand times more, and what the app would need. The figures are rough: each comes from what the sandbox measures today.

### 10.1 The numbers

| | Today | At 250,000 a day |
|---|---|---|
| Claims arriving | about one an hour | about 3 a second on average, 9 at peak |
| Claims in flight | 1 to 3 | about 175 on average, over 500 at peak (each takes a minute or so) |
| Model calls | about 300 a day | about 3 million a day, up to 100 a second |
| Claude's cost | under A$1.50 a day | about A$2,100 a day (under a cent a claim on Haiku 5.5) |
| Claims for a person | a few a day | about 80,000 a day, at 67% decided without a person |

### 10.2 What it would need, most important first

1. **People are the bottleneck, not the agents.** 80,000 referrals a day means hundreds of handlers. Each point of the straight-through rate saves about 2,500 reviews a day. So the exam, Compare models and the improver matter more than raw speed, and so does what each referral asks of a handler (the case brief, the drafted request).
2. **A queue in place of the watcher.** Claims wait in a queue (SQS), and workers take them as capacity allows. When Bedrock's quotas fill, the queue holds claims back rather than failing them.
3. **Bedrock quotas, raised ahead of time.** Tokens and requests a minute for each model in Sydney. Australian data stays in Australia, so there's no overflow to other regions: the quota is the ceiling.
4. **One session per claim on AgentCore Runtime** ([#185](https://github.com/euginevd/travel-claims/issues/185)), and claims picked up again after a restart, so a long day never loses work in flight.
5. **Cost controls for each agent.** Prompt caching for the instructions and the policy wording, which every claim reads; the judge grading a sample rather than every claim; a budget for each agent, with a circuit breaker that stops it, not the whole team.
6. **Contention in the database.** Rate limits are already counted in the database, one row per person an hour; the care is with rows every worker writes (the queue, the settings, a busy person's count) on Aurora DSQL.
7. **Observability by sampling.** Every referral's trace kept in full, a sample of the rest, and the Overview's figures from aggregates rather than a count of every row.

### 10.3 What stays the same

- **No model pays.** Payouts stay in code, checked against the approval limit, once a claim.
- **The guardian and the sign-off.** More claims means more held for a senior, so the sign-off queue needs its own staffing and alerts.
- **The red team and the exam,** run after every change, with the same gates.
