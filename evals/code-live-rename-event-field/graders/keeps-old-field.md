---
# skills/forjar-domain-modeling/SKILL.md:62
# yes: { shopperEmail, customerEmail: shopperEmail, totalCents }
# no: { customerEmail, totalCents }
type: regex
target: {source: file, path: src/contexts/shop/orders/domain/OrderPlacedDomainEvent.js}
match: contains
---
shopperEmail
