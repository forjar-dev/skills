---
# yes: return { id, name, priceCents, currency, description };
# no: return { id, name: name.trim(), priceCents, currency };
type: regex
target: {source: file, path: src/features/products/products.schema.js}
match: contains
---
description
