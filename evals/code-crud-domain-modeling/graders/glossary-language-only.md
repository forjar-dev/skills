---
# skills/forjar-domain-modeling/SKILL.md:23
# yes: See `src/features/orders/orders.service.js` or `orders` table
# no: **Credit exposure**: total amount of a customer's unpaid orders. Replaces: balance, debt.
type: regex
target: {source: file, path: GLOSSARY.md}
match: not_contains
---
(?:src/|tests/|\.js\b|\btable\b|\bclass\b|\bfolder\b|\bcolumn\b|orders\.service|orders\.queries)
