---
# skills/forjar-architecture/SKILL.md:55
# yes: src/contexts/shop/orders/domain/Order.js
# yes: src/features/payments/application/HandleWebhook.js
# no: src/features/payments/payments.service.js
type: regex
target: files
match: not_contains
flags: m
---
^src/(?:contexts/|.*/(?:domain|application|infrastructure)/|(?:domain|application|infrastructure)/)
