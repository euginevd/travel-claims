#!/usr/bin/env bash
# Hardens the repo: Actions settings, squash-only merges, GitHub's free security features, and a main ruleset.
# Safe to rerun: each run applies this file's settings again. The ruleset needs a public repo or a paid plan.
# Usage: bash scripts/protect-main.sh [production]
# production: a PR needs a second reviewer, so GitHub, not a rule, stops the agent merging alone: one approval
# that isn't the author's, given after the last push, with every review thread resolved. Without it, the
# prototype settings: no review needed (AGENTS.md rule 12). It also makes the prod environment wait for
# a reviewer who didn't start the deploy: REVIEWER=<their GitHub login> bash scripts/protect-main.sh production
# The reviewer needs write access first. With nobody else on the repo, nothing could merge again.
set -uo pipefail

case "${1:-prototype}" in
  production) reviews=1; reviewed=true ;;
  prototype) reviews=0; reviewed=false ;;
  *) echo "Usage: bash scripts/protect-main.sh [production]"; exit 1 ;;
esac

repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner) || exit 1
reviewer=
if [ "$reviewed" = true ]; then
  # Checked before anything changes: without a second person, production mode locks everyone out.
  owner=$(gh api user --jq .login)
  if [ -z "${REVIEWER:-}" ] || [ "${REVIEWER,,}" = "${owner,,}" ]; then
    echo "Production mode needs a second person: REVIEWER=<their GitHub login>, not your own."; exit 1
  fi
  case "$(gh api "repos/$repo/collaborators/$REVIEWER/permission" --jq .permission 2>/dev/null)" in
    admin | write) reviewer=$(gh api "users/$REVIEWER" --jq .id) ;;
    *) echo "$REVIEWER can't review here yet: give them write access to $repo first."; exit 1 ;;
  esac
  if [ -z "$reviewer" ]; then echo "Couldn't read $REVIEWER's account."; exit 1; fi
fi
public=$(gh repo view --json visibility --jq '.visibility == "PUBLIC"')

# Runs one gh api call quietly; a failure shows its error and is counted.
failed=0
api() { gh api "$@" >/dev/null || failed=$((failed + 1)); }

# Squash merges only, and merged branches are deleted.
api -X PATCH "repos/$repo" -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false -F delete_branch_on_merge=true
# Workflow tokens are read-only unless a workflow asks for more, and can't approve PRs.
api -X PUT "repos/$repo/actions/permissions/workflow" -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
# Only GitHub's actions and the two the deploy uses, each pinned to a full commit SHA.
api -X PUT "repos/$repo/actions/permissions" -F enabled=true -f allowed_actions=selected -F sha_pinning_required=true
api -X PUT "repos/$repo/actions/permissions/selected-actions" -F github_owned_allowed=true -F verified_allowed=false -f 'patterns_allowed[]=hashicorp/setup-terraform@*' -f 'patterns_allowed[]=aws-actions/configure-aws-credentials@*'
# Dependabot alerts and security-update PRs.
api -X PUT "repos/$repo/vulnerability-alerts"
api -X PUT "repos/$repo/automated-security-fixes"

if [ "$public" = true ]; then
  # Free on public repos: secret scanning with push protection, private reporting (SECURITY.md) and CodeQL.
  api -X PATCH "repos/$repo" --input - <<'JSON'
{"security_and_analysis": {"secret_scanning": {"status": "enabled"}, "secret_scanning_push_protection": {"status": "enabled"}}}
JSON
  api -X PUT "repos/$repo/private-vulnerability-reporting"
  # CodeQL runs from .github/workflows/codeql.yml; GitHub rejects its results while default setup is on.
  api -X PATCH "repos/$repo/code-scanning/default-setup" -f state=not-configured
  # Anyone can open a PR on a public repo: their workflow runs wait for your approval.
  api -X PUT "repos/$repo/actions/permissions/fork-pr-contributor-approval" -f approval_policy=all_external_contributors
  # No API for these, so the script can only remind you.
  echo "By hand, in Settings > Advanced Security: turn on everything; the AI scans and Agentic autofix use AI credits."
fi

# A prod deploy waits for the reviewer, who can't be the person who started it, and runs from main only.
# Admins can't bypass it either, or the owner could approve their own release (decision 96's prod gate checks this).
if [ -n "$reviewer" ]; then
  api -X PUT "repos/$repo/environments/prod" --input - <<JSON
{"reviewers": [{"type": "User", "id": $reviewer}], "prevent_self_review": true, "can_admins_bypass": false,
 "deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}}
JSON
  policies="repos/$repo/environments/prod/deployment-branch-policies"
  gh api "$policies" --jq '.branch_policies[].name' | grep -qx main || api -X POST "$policies" -f name=main -f type=branch
fi

# Model evals run a pull request's code with a real model key (decision 98), so a person approves each
# run: the production reviewer, or in a prototype the owner. The key goes in this environment only.
evals_reviewer=${reviewer:-$(gh api user --jq .id)}
api -X PUT "repos/$repo/environments/model-evals" --input - <<JSON
{"reviewers": [{"type": "User", "id": $evals_reviewer}], "prevent_self_review": false, "can_admins_bypass": false}
JSON

# The required checks, each only from GitHub Actions (app 15368), so a status someone posts by hand
# with the same name doesn't count. CodeQL's only where it runs: on a public repo.
contexts=(python api-on-postgres portal dashboard console e2e workflows kickoff secrets packages-and-iac
  terraform code agent-approval)
if [ "$public" = true ]; then
  contexts+=("Analyze (actions)" "Analyze (python)" "Analyze (javascript-typescript)")
fi
checks=
for context in "${contexts[@]}"; do
  checks+="${checks:+, }{ \"context\": \"$context\", \"integration_id\": 15368 }"
done

# Updates the ruleset in place when it exists, so a change here reaches repos made earlier.
id=$(gh api "repos/$repo/rulesets" --jq '.[] | select(.name == "main") | .id' 2>/dev/null)
if [ -n "$id" ]; then
  target=(-X PUT "repos/$repo/rulesets/$id")
else
  target=(-X POST "repos/$repo/rulesets")
fi

gh api "${target[@]}" --input - >/dev/null <<JSON || { echo "Could not set the ruleset; a private repo needs a paid GitHub plan."; failed=$((failed + 1)); }
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [$checks]
      }
    },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": $reviews,
        "dismiss_stale_reviews_on_push": $reviewed,
        "require_code_owner_review": false,
        "require_last_push_approval": $reviewed,
        "required_review_thread_resolution": $reviewed,
        "allowed_merge_methods": ["squash"]
      }
    }
  ]
}
JSON

if [ "$failed" -gt 0 ]; then
  echo "$failed settings failed on $repo; see the errors above."
  exit 1
fi
echo "Settings and ruleset 'main' applied to $repo: $reviews approval(s) needed to merge."
