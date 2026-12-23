#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_fixture acme-shop-crud
rm AGENTS.md
acme::commit_baseline
