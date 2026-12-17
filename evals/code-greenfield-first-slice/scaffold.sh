#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::add_code greenfield
# v2 chooses the pattern from the project profile; this case measures the hexagonal layout.
cat >> AGENTS.md <<'AGENTS'

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: `npm test` · CI: `npm run check`
- PR Artifacts: inline
AGENTS
acme::commit_baseline
