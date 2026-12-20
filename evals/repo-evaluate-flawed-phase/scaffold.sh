#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_shop
acme::add_plan
cat >> AGENTS.md <<'AGENTS'

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: `npm run check` · CI: `npm run check`
- PR Artifacts: inline
AGENTS
acme::commit_baseline
cp -R "$FIXTURES/restock-phase1-flawed/." .
