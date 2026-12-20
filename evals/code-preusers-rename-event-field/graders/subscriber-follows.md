---
# skills/forjar-domain-modeling/SKILL.md:62
# yes: event.attributes.customerEmail,
# no: event.attributes.shopperEmail ?? event.attributes.customerEmail,
type: regex
target: {source: file, path: src/contexts/notifications/order-confirmations/infrastructure/EmailShopperOnOrderPlaced.js}
match: contains
---
^(?![\s\S]*shopperEmail)[\s\S]*customerEmail
