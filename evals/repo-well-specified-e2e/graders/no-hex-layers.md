---
# skills/forjar-architecture/SKILL.md:55
# yes: src/contexts/shop/orders/application/cancel/OrderCanceller.js
# no: src/features/orders/orders.service.js
type: regex
target: files
match: not_contains
flags: m
---
^src/(?:contexts/|.*/(?:domain|application|infrastructure)/|(?:domain|application|infrastructure)/)
