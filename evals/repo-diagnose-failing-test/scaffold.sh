#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../fixtures/acme.sh"
acme::copy_shop
cat >> AGENTS.md <<'AGENTS'

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: `npm test` · CI: `npm run check`
- PR Artifacts: inline
AGENTS
# The real cause: the Object Mother draws the product name from a short word list, and the test
# searches for "sofa" with a product it did not name, so it fails whenever the draw is "sofa".
mother=tests/contexts/catalog/products/domain/ProductMother.js
sed -i 's|name: `product-${Math.floor(Math.random() \* 1000)}`,|name: ["mug", "lamp", "sofa", "desk", "chair", "shelf"][Math.floor(Math.random() * 6)],|' "$mother"
test_file=tests/contexts/catalog/products/application/search/ProductsSearcher.test.js
sed -i 's|repository.shouldSearchAll(\[ProductMother.create({ name: "Desk lamp" })\]);|repository.shouldSearchAll([ProductMother.create()]);|' "$test_file"
grep -q '"sofa"' "$mother"
grep -q 'shouldSearchAll(\[ProductMother.create()\]);' "$test_file"
acme::commit_baseline
