---
type: regex
target: {source: file, path: src/contexts/shop/orders/domain/OrderPlacedDomainEvent.js}
match: contains
---
^(?![\s\S]*shopperEmail)[\s\S]*customerEmail
