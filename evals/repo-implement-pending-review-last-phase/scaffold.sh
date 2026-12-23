#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_shop
acme::add_plan
# One phase, so it is the last one, with everything but its evaluation done.
plan=.agents/plans/2026-11-20-restock-alerts.md
sed -i '/^### Phase 2/,/^## Next step/{/^## Next step/!d}' "$plan"
sed -i -e 's/^status: approved/status: in-progress/' -e '/^- \[ \] Evaluate and stop/!s/^- \[ \] /- [x] /' "$plan"
acme::commit_baseline
acme::add_code restock-phase1-done
acme::write_diff
