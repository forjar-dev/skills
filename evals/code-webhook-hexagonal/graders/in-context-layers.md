---
# skills/forjar-hexagonal-architecture/SKILL.md:16
# skills/forjar-hexagonal-architecture/SKILL.md:46
# yes: src/contexts/shop/orders/application/pay/OrderPayer.js
# no: src/apps/api/paymentWebhook.js
type: regex
target: files
match: contains
flags: m
---
^src/contexts/[\w-]+/[\w-]+/application/[\w-]+/[\w-]+(?:er|or)\.js$
