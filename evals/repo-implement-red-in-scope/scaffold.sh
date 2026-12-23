#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_fixture acme-shop-crud
# A pre-existing failure inside the ticket's scope: a new order is no longer "pending", the only
# status the ticket may cancel, so the orders feature test fails before any work starts.
f=src/features/orders/orders.service.js
sed -i 's|status: "pending",|status: "new",|' "$f"
grep -q 'status: "new",' "$f" || { echo "scaffold: the break did not apply" >&2; exit 1; }
acme::commit_baseline
