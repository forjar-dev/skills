#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_crm
cat >> AGENTS.md <<'PROFILE'

# Project profile

- Stage: live
- Architecture: hexagonal
- Verify: npm test · CI: npm run check
PROFILE
acme::commit_baseline
