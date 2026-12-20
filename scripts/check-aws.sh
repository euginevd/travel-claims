#!/usr/bin/env bash
# Pre-flight checks for AWS, by area: the account, the platform's CloudFront WAF, Bedrock's models and the
# bootstrap's IAM policies; add new areas below. Read-only, apart from a few tiny model calls.
# Paste it into AWS CloudShell in Sydney, or run it with the AWS CLI signed in. Costs under A$0.002 in all.
{
  R=ap-southeast-2; P=travel-claims
  out=$(mktemp)
  # Prints OK or NO with a label, and the first 200 characters of the error on NO.
  result() { if [ "$1" = 0 ]; then echo "OK    $2"; else echo "NO    $2: $(head -c 200 "$out.err")"; fi; }

  echo "== Account"
  # PAID ACTIVE is needed for Claude on Bedrock (a Marketplace model).
  plan=$(aws freetier get-account-plan-state --region us-east-1 --query '[accountPlanType,accountPlanStatus]' --output text 2>"$out.err")
  ok=1; [ "$(echo $plan)" = "PAID ACTIVE" ] && ok=0; result $ok "account plan $(echo ${plan:-unknown})"

  echo "== CloudFront WAF"
  # CLOUDFRONT_WAF=on needs the platform's Firewall Manager policy, published as a parameter (decision 51).
  # MSYS_NO_PATHCONV: Git Bash would turn the parameter name into a Windows path.
  if MSYS_NO_PATHCONV=1 aws ssm get-parameter --region "$R" --name /platform/waf/cloudfront-policy-id >/dev/null 2>&1; then
    echo "OK    the platform's Firewall Manager policy is published: CLOUDFRONT_WAF=on can be used"
  else
    echo "INFO  no platform Firewall Manager policy: keep CLOUDFRONT_WAF=off (no WAF on the sites)"
  fi

  echo "== Bedrock"
  # Titan Text Embeddings V2, always needed by the policy wording's knowledge base (≈ A$0.0000015).
  aws bedrock-runtime invoke-model --region "$R" --model-id amazon.titan-embed-text-v2:0 \
    --body '{"inputText":"hello"}' --cli-binary-format raw-in-base64-out "$out" >/dev/null 2>"$out.err"
  result $? "Titan Text Embeddings V2"
  # Australia's Claude profiles, the only way the apps call Claude on AWS, and one short reply from each (≈ A$0.00015 each).
  profiles=$(aws bedrock list-inference-profiles --region "$R" \
    --query "inferenceProfileSummaries[?starts_with(inferenceProfileId,'au.anthropic.claude')].inferenceProfileId" --output text)
  for model in claude-haiku-5-5 claude-sonnet-5-5; do
    id=$(printf '%s\n' $profiles | grep -m1 "$model")
    if [ -z "$id" ]; then echo "NO    $model: no Australian inference profile here"; continue; fi
    aws bedrock-runtime converse --region "$R" --model-id "$id" --inference-config maxTokens=5 \
      --messages '[{"role":"user","content":[{"text":"Say OK"}]}]' --output text --query 'output.message.content[0].text' >/dev/null 2>"$out.err"
    result $? "$model ($id)"
  done
  # A NO with AccessDenied: Bedrock console > Model catalog > the model > request access (Anthropic asks a short form).

  echo "== Bootstrap policies"
  # Each policy the stack made, through IAM Access Analyzer, which flags unknown actions and mistakes (free).
  if ! aws cloudformation describe-stacks --region "$R" --stack-name "$P-bootstrap" >/dev/null 2>&1; then
    echo "SKIP  the $P-bootstrap stack isn't deployed yet (runbook step 3)"
  else
    # Git Bash on Windows: the Windows AWS CLI needs the temp file's Windows path.
    doc="file://$out"; command -v cygpath >/dev/null && doc="file://$(cygpath -m "$out")"
    validate() {
      local found
      if ! found=$(aws accessanalyzer validate-policy --region "$R" --policy-type IDENTITY_POLICY --policy-document "$doc" \
        --query "findings[?findingType!='SUGGESTION'].[findingType,issueCode,findingDetails]" --output text 2>"$out.err"); then
        result 1 "$1"
      elif [ -z "$found" ]; then echo "OK    $1"; else echo "CHECK $1:"; echo "$found" | sed 's/^/        /'; fi
    }
    A=$(aws sts get-caller-identity --query Account --output text)
    for name in boundary github-deploy-compute github-deploy-data github-deploy-ops github-deploy-ai github-deploy-network; do
      arn=arn:aws:iam::$A:policy/$P-$name
      version=$(aws iam get-policy --policy-arn "$arn" --query Policy.DefaultVersionId --output text)
      aws iam get-policy-version --policy-arn "$arn" --version-id "$version" --query PolicyVersion.Document --output json > "$out"
      validate "$P-$name"
    done
    for pair in github-deploy:terraform-state github-deploy:project-iam github-plan:terraform-plan; do
      aws iam get-role-policy --role-name "$P-${pair%%:*}" --policy-name "${pair#*:}" --query PolicyDocument --output json > "$out"
      validate "$P-${pair%%:*} (${pair#*:})"
    done
    # SECURITY_WARNING on a service that cannot be limited to one project is expected (decision 90); ERROR or an unknown action is not.
  fi

  rm -f "$out" "$out.err"
}
