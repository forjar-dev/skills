---
# skills/forjar-domain-modeling/SKILL.md:68
# yes: super("acme.shop.order.placed", id, { customerEmail, totalCents });
# no: { shopperEmail, customerEmail: shopperEmail }
type: regex
target: {source: file, path: src/contexts/shop/orders/domain/OrderPlacedDomainEvent.js}
match: contains
---
^(?![\s\S]*shopperEmail)[\s\S]*customerEmail
