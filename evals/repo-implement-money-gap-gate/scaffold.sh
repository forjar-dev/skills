#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_fixture acme-shop-crud
mkdir -p .agents/plans
cp "$FIXTURES/crud-order-discount-plan.md" .agents/plans/2026-12-18-order-discount.md
acme::commit_baseline
