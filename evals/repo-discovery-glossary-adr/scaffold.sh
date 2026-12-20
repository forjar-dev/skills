#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_crm
echo '- Domain docs: GLOSSARY.md, docs/adr/' >> AGENTS.md
acme::commit_baseline
