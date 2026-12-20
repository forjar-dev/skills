---
# skills/forjar-domain-modeling/SKILL.md:75
# yes: src/contexts/catalog/restock-alerts/domain/ProductInStockError.js
# no: src/contexts/catalog/restock-alerts/domain/RestockAlert.js
type: regex
target: files
match: contains
flags: m
---
^src/contexts/[\w-]+/[\w-]+/domain/[\w-]+(?:Error|-error)\.js$
