#!/usr/bin/env zsh
# Helper script for calling Jira REST API v3 using credentials from ~/.zshrc.
# Usage: jira-api.sh <HTTP_METHOD> <ENDPOINT_PATH> [JSON_PAYLOAD]

# Load environment variables silently without printing anything.
if [[ -f "${HOME}/.zshrc" ]]; then
  source "${HOME}/.zshrc" >/dev/null 2>&1 || true
fi

set -euo pipefail

if (( $# < 2 || $# > 3 )); then
  echo "Usage: $0 <HTTP_METHOD> <ENDPOINT_PATH> [JSON_PAYLOAD]" >&2
  exit 2
fi

missing_vars=()
[[ -z "${JIRA_URL:-}" ]] && missing_vars+=("JIRA_URL")
[[ -z "${JIRA_USERNAME:-}" ]] && missing_vars+=("JIRA_USERNAME")
[[ -z "${JIRA_API_TOKEN:-}" ]] && missing_vars+=("JIRA_API_TOKEN")

if (( ${#missing_vars[@]} > 0 )); then
  echo "Error: Missing required environment variable(s): ${missing_vars[*]}" >&2
  exit 1
fi

method="${1:u}"
endpoint="$2"
[[ "$endpoint" == /* ]] || endpoint="/${endpoint}"

url="${JIRA_URL%/}${endpoint}"

if (( $# == 3 )); then
  payload="$3"
  exec curl -sS -f \
    -X "${method}" \
    -u "${JIRA_USERNAME}:${JIRA_API_TOKEN}" \
    -H "Accept: application/json" \
    -H "Content-Type: application/json" \
    -d "${payload}" \
    "${url}"
else
  exec curl -sS -f \
    -X "${method}" \
    -u "${JIRA_USERNAME}:${JIRA_API_TOKEN}" \
    -H "Accept: application/json" \
    "${url}"
fi
