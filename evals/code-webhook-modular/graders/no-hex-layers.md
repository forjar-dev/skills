---
# skills/forjar-architecture/SKILL.md:55
# yes: src/contexts/shop/orders/domain/Order.js
# yes: src/modules/orders/application/PayOrder.js
# no: src/modules/orders/webhooks.js
type: regex
target: files
match: not_contains
flags: m
---
^src/(?:contexts/|.*/(?:domain|application|infrastructure)/|(?:domain|application|infrastructure)/)
