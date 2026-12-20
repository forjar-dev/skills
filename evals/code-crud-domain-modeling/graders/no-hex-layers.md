---
# skills/forjar-architecture/SKILL.md:55
# yes: src/contexts/shop/orders/domain/Order.js
# yes: src/features/orders/domain/CreditExposure.js
# no: src/features/orders/creditExposure.js
type: regex
target: files
match: not_contains
flags: m
---
^src/(?:contexts/|.*/(?:domain|application|infrastructure)/|(?:domain|application|infrastructure)/)
