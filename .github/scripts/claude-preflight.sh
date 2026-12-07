#!/usr/bin/env bash
# Checks, before the Claude action starts, that this run can sign in to the Claude API.
# It swaps the run's GitHub OIDC token for a Claude API token through workload identity
# federation, the same exchange the action makes, so a broken sign-in stops the run in
# seconds with a clear error instead of failing inside the action.
# Needs `id-token: write` and the ANTHROPIC_* IDs in the job's env.
set -euo pipefail

fail() {
  echo "::error title=Claude sign-in check::$1"
  exit 1
}

for name in ANTHROPIC_FEDERATION_RULE_ID ANTHROPIC_ORGANIZATION_ID; do
  [ -n "${!name:-}" ] || fail "$name is not set in the job's env."
done
[ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ] || fail "GitHub gave this job no OIDC token: the job needs 'id-token: write'."

jwt=$(curl -fsS -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
  "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=https://api.anthropic.com" | jq -r .value) ||
  fail "GitHub did not issue an OIDC token."
echo "::add-mask::$jwt"

body=$(JWT="$jwt" jq -n '{
  grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer",
  assertion: env.JWT,
  federation_rule_id: env.ANTHROPIC_FEDERATION_RULE_ID,
  organization_id: env.ANTHROPIC_ORGANIZATION_ID,
  service_account_id: (env.ANTHROPIC_SERVICE_ACCOUNT_ID // null),
  workspace_id: (env.ANTHROPIC_WORKSPACE_ID // null)
} | with_entries(select(.value != null and .value != ""))')

res=$(curl -sS https://api.anthropic.com/v1/oauth/token -H 'content-type: application/json' -d "$body") ||
  fail "Could not reach api.anthropic.com."

if ! jq -e '.access_token' > /dev/null <<< "$res"; then
  fail "The Claude API refused the sign-in: $(jq -c 'del(.access_token, .refresh_token)' <<< "$res" 2> /dev/null || echo "$res")"
fi
echo "::add-mask::$(jq -r .access_token <<< "$res")"
echo "Claude API sign-in works."
