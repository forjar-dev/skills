#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_crm
cat >> AGENTS.md <<'DOC'

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: npm test · CI: npm run check
- Domain docs: GLOSSARY.md, docs/adr/
DOC
acme::commit_baseline
