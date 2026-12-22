#!/usr/bin/env bash
# Runs one gh or git command as the coding agent's GitHub App (decision 98), not as the person.
# The App opens and pushes pull requests; it has no workflows, administration or actions
# permission, so it can't change a workflow, a ruleset or a deploy, and its pull requests wait
# for a person's approval (the agent-approval check). The token lasts an hour, is narrowed to
# this repo with contents and pull-requests write, and isn't printed. A control only where the
# agent runs without the person's own GitHub login (decision 98).
#
# Setup, once, by a person: docs/runbooks/coding-agent.md. Then, from the repo:
#   bash scripts/agent-as.sh git push -u origin my-branch
#   bash scripts/agent-as.sh gh pr create --fill
#   bash scripts/agent-as.sh git commit -m "One line"    (authored and committed as the App)
# Settings, from the environment: AGENT_APP_CLIENT_ID (the App's client ID), AGENT_APP_SLUG
# (its name in URLs), AGENT_APP_KEY (path to its private key, kept outside the repo).
set -euo pipefail

case "${1:-}" in
  gh | git) ;;
  *) echo "Usage: bash scripts/agent-as.sh gh|git <arguments>"; exit 1 ;;
esac
for name in AGENT_APP_CLIENT_ID AGENT_APP_SLUG AGENT_APP_KEY; do
  if [ -z "${!name:-}" ]; then echo "$name isn't set: see docs/runbooks/coding-agent.md"; exit 1; fi
done
if [ ! -r "$AGENT_APP_KEY" ]; then echo "Can't read the App's key at AGENT_APP_KEY"; exit 1; fi
if [ "$1" = gh ] && [ "${2:-}" = pr ] && [ "${3:-}" = merge ]; then
  echo "The agent doesn't merge: a person does, after approving"; exit 1
fi
# Commands that would show the token. The App's permissions, not this list, are the limit.
case "$1 ${2:-}" in
  "gh auth" | "git config" | "git credential" | "git var")
    echo "$1 $2 would show the App's token"; exit 1 ;;
esac

repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

# A ten-minute JWT signed with the App's key, used only to ask for the installation token.
now=$(date +%s)
header=$(printf '{"alg":"RS256","typ":"JWT"}' | b64url)
payload=$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' "$((now - 60))" "$((now + 540))" "$AGENT_APP_CLIENT_ID" | b64url)
signature=$(printf '%s.%s' "$header" "$payload" | openssl dgst -sha256 -sign "$AGENT_APP_KEY" -binary | b64url)
jwt="$header.$payload.$signature"

# gh sends this Authorization header in place of its own login.
app() { gh api -H "Authorization: Bearer $jwt" "$@"; }
installation=$(app "repos/$repo/installation" --jq .id)
token=$(app -X POST "app/installations/$installation/access_tokens" --input - --jq .token <<JSON
{"repositories": ["${repo#*/}"], "permissions": {"contents": "write", "pull_requests": "write"}}
JSON
)
if [ -z "$token" ] || [ "$token" = null ]; then echo "Couldn't get the App's token"; exit 1; fi
unset jwt

bot="${AGENT_APP_SLUG}[bot]"
id=$(GH_TOKEN="$token" gh api "users/$bot" --jq .id)
export GIT_AUTHOR_NAME="$bot" GIT_COMMITTER_NAME="$bot"
export GIT_AUTHOR_EMAIL="$id+$bot@users.noreply.github.com" GIT_COMMITTER_EMAIL="$id+$bot@users.noreply.github.com"
if [ "$1" = gh ]; then
  GH_TOKEN="$token" exec "$@"
fi
# git: the token goes in a header for github.com only, through the environment, never a remote URL.
basic=$(printf 'x-access-token:%s' "$token" | openssl base64 -A)
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="http.https://github.com/.extraheader" \
  GIT_CONFIG_VALUE_0="AUTHORIZATION: basic $basic" exec "$@"
