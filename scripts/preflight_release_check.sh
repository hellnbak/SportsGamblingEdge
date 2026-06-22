#!/bin/bash
set -e

echo "Running release preflight checks..."

if git ls-files | grep -E '(^|/)\.env$|(^|/)\.env\.' | grep -v '.env.example'; then
  echo "ERROR: env file appears to be tracked."
  exit 1
fi

PATTERNS=(
  "api[_-]?key"
  "secret[_-]?key"
  "access[_-]?key"
  "session[_-]?token"
  "bearer "
  "password="
  "aws_access_key_id"
  "aws_secret_access_key"
  "BEGIN PRIVATE KEY"
  "BEGIN RSA PRIVATE KEY"
)

for pattern in "${PATTERNS[@]}"; do
  if git grep -i -n "$pattern" -- . ':!README.md' ':!SECURITY.md' ':!RELEASE_CHECKLIST.md' ':!.env.example' ':!scripts/preflight_release_check.sh'; then
    echo "WARNING: Potential secret-like pattern found: $pattern"
  fi
done

if git ls-files | grep -E '^(raw_data/scrapes|raw_data/odds|models)/'; then
  echo "ERROR: raw_data scrape/odds or model artifact files are tracked."
  exit 1
fi

echo "Preflight checks completed. Review warnings above before release."
