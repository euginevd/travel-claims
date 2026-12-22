---
type: runbook
owner: AI engineers
status: switched off
last-reviewed: 2026-12-20
---

# Deploy to dev and tear it down

## When to use

Deploying the whole app to a `dev` account that has none of it, or removing all of it.

## Who runs it

An AI engineer, with the owner's go-ahead. The AWS work runs in GitHub Actions with the deploy role.

## Steps

Deploys are switched off: the workflows do nothing until the repository variable `PROJECT_NAME` is set, and it isn't. These steps are the record of how the app was deployed to its own `dev` account in November 2026, tested and torn down. Don't run them without the owner's go-ahead.

**Time and cost:** about 1.5 hours to deploy and 45 minutes to tear down. About A$1.50 to A$3 a month idle with the default settings ([costs](../costs.md)); the recommended ones add about A$250 to A$330 a month, mostly the private network. About A$4.50 to A$9 a day in use, mostly AgentCore Runtime ([lesson 7](../lessons.md)); $0 after tear down.

### On the landing zone

These steps are for a standalone account, which has no landing zone. On the landing zone there's no bootstrap and no `github-setup.sh`:

1. The landing zone vends the `tcla` accounts, and sets each GitHub environment's roles, state bucket, network and tags.
2. Check that everything in [landing-zones #273](https://github.com/euginevd/landing-zones/issues/273) is done. Until then a deploy fails.
3. Setting the repository variable `PROJECT_NAME` to `tcla` switches deploys on. `TARGET=test bash scripts/deploy-aws.sh apply` makes the first deploy to test. Then set the repository variable `TEST_API_URL` to the functions unit's `urls.api` output.
4. The `promote` workflow takes a release to test and runs the exam against `TEST_API_URL`. Prod stays off in this repo.
5. Tearing down leaves the log groups and the guardrail: the landing zone's policies don't let a team delete either, so its platform team does.

### How it fits together

| Part | What it does |
|---|---|
| Bootstrap | CloudFormation you deploy once: GitHub's keyless sign-in, the state bucket, plan, deploy and read-only troubleshoot roles, and a boundary on every Terraform role. |
| GitHub | Variables and secrets: the roles and bucket the workflows use, and the switch that turns deploys on. |
| `aws` workflow | Ten Terraform units in `infra/aws/`, planned with the plan role and applied with the deploy role, from `main` only. |
| `images` workflow | The four app images into ECR, and the web apps into S3. |

Scripts run on your machine (with `gh`) or pasted into CloudShell; the AWS work runs in GitHub Actions. One unit at any time: `gh workflow run aws.yml -f target=dev -f unit=<unit>` (add `-f action=destroy` to remove it).

### 1. Merge the branch

The workflows deploy only from `main`, and only once step 4 switches deploys on.

### 2. Check the account (1 minute)

Paste [scripts/check-aws.sh](../../scripts/check-aws.sh) into AWS CloudShell in Sydney (under A$0.002). Success means:

1. The account plan is `PAID ACTIVE`.
2. Titan Text Embeddings V2 answers (needed now).
3. Claude Haiku and Sonnet 5.5 answer on Bedrock in Australia.
4. After step 3, IAM Access Analyzer finds no `ERROR` or unknown action in the bootstrap. A `SECURITY_WARNING` on a service whose ARNs can't name one project is expected (trade-off 3).

### 3. Deploy the bootstrap (3 minutes)

1. In the CloudFormation console in Sydney, create a stack named `travel-claims-bootstrap` from `infra/aws/bootstrap/bootstrap.yaml`, keeping every default except `BudgetEmail`, the address for the account's budget alerts (rule 28: always set it; confirm the email AWS sends). To use `DOMAIN_NAME`, give `HostedZoneId` the zone's ID: without it the pipeline can't change DNS.
2. A stack made before decision 36 needs **Update stack** with the new template.
3. Paste `check-aws.sh` again.

### 4. Set up GitHub (1 minute)

1. Put these in `.env` (git-ignored):
   - `TF_STATE_BUCKET`, `AWS_PLAN_ROLE_ARN`, `AWS_DEPLOY_ROLE_ARN`: the stack's **Outputs**, not needed if the AWS CLI is signed in. Their names are fixed: `travel-claims-tfstate-<account>`, `travel-claims-github-plan`, `travel-claims-github-deploy`.
   - Optional settings, such as `ALERT_EMAIL`, `CLOUDFRONT_WAF`, `NETWORK_MODE` and `API_GATEWAY`: see [the platform spec's settings](../spec/platform.md#9-settings). The platform team's pieces are assumed (decision 41).
2. Run `bash scripts/github-setup.sh`. It prints no value and sets, under the repo's **Settings**:

   | Where | What |
   |---|---|
   | Environments > `aws-dev-plan` | The state bucket and plan role. |
   | Environments > `aws-dev-apply` | The state bucket and deploy role. |
   | Secrets and variables > Actions > Variables | `STANDALONE`, the optional settings, and `PROJECT_NAME` last, which switches deploys on. |

3. Missing environments are created: `aws-dev-plan` with no rules, `aws-dev-apply` from `main` only with no reviewer (AGENTS.md rule 26). You still see each PR's plan and cost before merging.
4. Success: `gh variable list` shows the names.

### 5. Deploy (about an hour)

```bash
bash scripts/deploy-aws.sh apply
```

It runs each workflow in turn and waits, because each unit reads what earlier ones made:

| # | Run | Makes |
|---|---|---|
| 1 | `registry` | ECR repositories for the four app images. |
| 2 | `secrets` | A Parameter Store SecureString for the apps' settings. |
| 3 | `database` | Aurora DSQL for records; DynamoDB tables for agent checkpoints and Copilot chats. |
| 4 | `storage` | An S3 bucket for receipts. |
| 5 | `identity` | Cognito pools for customers, handlers, AI engineers and services; AgentCore workload identities. |
| 6 | `guardrail` | Bedrock Guardrails on customers' text and on the model's answers and letters. |
| 7 | `images` | Builds the four app images and pushes them to ECR. |
| 8 | `functions` | Lambda functions: the api, the context server and the Copilot. |
| 9 | `agent` | AgentCore Runtime, two Gateways with Policy allow-lists, Memory, and a Knowledge Base on S3 Vectors. |
| 10 | `web` | S3 and CloudFront for the four websites. |
| 11 | `monitoring` | CloudWatch alarms, an SNS email topic, and model invocation logging. |
| 12 | `images` | Uploads the web apps to S3, now that their sites exist. |

1. If a run fails, the script stops: fix it, run that unit alone, then the rest.
2. If `ALERT_EMAIL` is set, confirm the email AWS sends.
3. The script is needed only from nothing (first deploy, or after tear down), because a merge plans every unit at once and later units fail on what doesn't exist yet. After that, merges deploy on their own.

### Letting an agent troubleshoot

The bootstrap's `travel-claims-troubleshoot` role has AWS's `ReadOnlyAccess` and can't change anything (decision 46). Its `travel-claims-cli` user can only assume that role.

1. In CloudShell: paste [scripts/cli-key.sh](../../scripts/cli-key.sh). It replaces the user's access key and prints three lines.
2. Paste those lines into your own terminal, not an agent's chat; then `clear` CloudShell.
3. Add the role's profile to `~/.aws/config`:

```ini
[profile travel-claims-troubleshoot]
role_arn = arn:aws:iam::<account id>:role/travel-claims-troubleshoot
source_profile = travel-claims-cli
region = ap-southeast-2
```

4. Check it with `aws sts get-caller-identity --profile travel-claims-troubleshoot`, then tell the agent the profile's name. Sessions last an hour; tear down deletes the key, the user and the role.

### The backend on EKS (optional, switched off)

Decision 97. Costs money while it exists (the control plane and at least one node), so it's off by default.

1. Redeploy the bootstrap stack first, so the EKS boundary exists (`<project>-eks-boundary`). On the landing zone, it must vend that boundary into the GitHub environment as the variable `EKS_PERMISSIONS_BOUNDARY_ARN`; the plan stops without it.
2. Set `enabled = true` for the `kubernetes` unit, and apply it after `identity` and `registry`.
3. From inside the VPC (the endpoint is private), switch on network policy (`kubectl apply -f deploy/k8s/eks/cluster/network-policy.yaml`), install Kyverno and Argo CD (`bash scripts/cluster-platform.sh`), then `kubectl apply -k deploy/argocd/eks`.
4. Make the backend's Secret once, with random values:
   ```bash
   kubectl -n undercover create secret generic undercover \
     --from-literal=POSTGRES_USER=undercover --from-literal=POSTGRES_DB=undercover \
     --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)" --from-literal=HANDLER_PASSWORD="$(openssl rand -hex 24)" \
     --from-literal=UNDERCOVER_API_KEY="$(openssl rand -hex 32)" \
     --from-literal=ANTHROPIC_API_KEY=unused --from-literal=ANTHROPIC_WORKSPACE_ID=unused
   ```
5. Release: `APPS="api context agent copilot" bash scripts/k8s-release.sh <account>.dkr.ecr.ap-southeast-2.amazonaws.com/tcla <commit> refs/heads/main`, and set its output as the `undercover` Application's `kustomize.images`.
6. To remove it, first delete the backend and its volumes, which Terraform doesn't know about: `kubectl -n argocd delete application undercover`, `kubectl -n undercover delete pvc --all`, and wait until `aws ec2 describe-volumes --filters Name=tag:eks:cluster-name,Values=<cluster>` lists none. Then set `enabled = false` and apply: the cluster and its roles go.

The overlay reads dev's settings (`/tcla/dev/k8s/<app>`), the one environment the prototype runs. Nothing outside the cluster reaches the backend yet: there's no load balancer or ingress, so the apps on CloudFront keep using the Lambda api.

## How to confirm it worked

1. List the sites:
   ```bash
   aws cloudfront list-distributions --query "DistributionList.Items[?contains(Comment,'travel-claims')].[Comment,DomainName]" --output text
   ```
2. Open the project page and each app, and sign in with **Use test account**.
3. Make a claim in the portal and watch the agent work it in the dashboard.
4. If anything fails, read the Lambda logs, starting with `/aws/lambda/travel-claims-dev-api`. The api builds the schema on first start, so the first page may fail once; reload after a minute.

Proven on AWS on 2026-11-12 with the default settings. If a step fails, check `AGENTS.md`'s known mistakes 38 to 49 first, then record anything new in [lessons](../lessons.md).

## How to undo it

Tear down, about 45 minutes. Removes everything in AWS. The code, repo and GitHub environments stay, so steps 3 to 5 bring it back.

1. On your machine: `bash scripts/deploy-aws.sh destroy`. It removes the units, last made first, then `PROJECT_NAME`. If a run fails, fix it, destroy that unit alone, then run it again. With `NETWORK_MODE=private`, destroy `agent` again later: AgentCore keeps its network interfaces for up to 8 hours.
2. In CloudShell: paste [scripts/teardown-aws.sh](../../scripts/teardown-aws.sh). Success prints `Clean but the bootstrap`; `LEFT` lists what remains. CloudFront takes up to 15 minutes, so paste it again if only CloudFront is left.
3. The agent confirms the account is empty through its read-only troubleshoot role.
4. Last, in CloudShell: paste [scripts/teardown-bootstrap.sh](../../scripts/teardown-bootstrap.sh). It deletes the state bucket, the CLI user's key and the bootstrap stack, and prints `Clean` or `LEFT`. It stops if another repo's roles use its GitHub sign-in.

## Who to tell

The owner, before a deploy and after a tear down. The next day, compare Cost Explorer with [costs](../costs.md).
