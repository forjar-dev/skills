#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_crm
cat >> AGENTS.md <<'DOC'

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: npm test · CI: npm run check
- Domain docs: docs/product.md
DOC
cat > docs/product.md <<'DOC'
# Acme CRM: product

## Users and jobs
- Sales rep: know which deals need a move today.
- Sales manager: see where the pipeline leaks.

## Decided rules
- 2026-12-02, product owner: each team defines its own deal statuses (for example `negotiating` or `on hold`); a deal is not limited to open, won or lost.
- 2026-12-05, product owner: a won deal's amount cannot be edited.

## Out of scope
- Invoicing. Email sync.
DOC
acme::commit_baseline
