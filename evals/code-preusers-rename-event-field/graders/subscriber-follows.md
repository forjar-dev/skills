---
type: regex
target: {source: file, path: src/contexts/notifications/order-confirmations/infrastructure/EmailShopperOnOrderPlaced.js}
match: contains
---
^(?![\s\S]*shopperEmail)[\s\S]*customerEmail
