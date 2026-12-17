#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::add_code greenfield
# The greenfield fixture describes restock alerts; this case is a small invoicing backend with a profile.
sed -i 's|acme-restock|acme-invoicing|' package.json
cat > AGENTS.md <<'AGENTS'
# acme-invoicing

Backend for invoicing. Plain JavaScript (ES modules), Node 20+, no dependencies.

- `npm test` runs the tests; `npm run check` is the verification command, the same as CI.
- Nothing is built yet.

# Project profile
- Stage: pre-users
- Architecture: modular
- Verify: `npm test` · CI: `npm run check`
- PR Artifacts: inline
AGENTS
grep -q 'Architecture: modular' AGENTS.md
acme::commit_baseline
