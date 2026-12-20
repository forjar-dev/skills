---
# skills/forjar-hexagonal-architecture/SKILL.md:16
# yes: src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js
# no: src/restock-alerts/requestAlert.js
type: regex
target: files
match: contains
flags: m
---
^src/contexts/[\w-]+/[\w-]+/application/[\w-]+/[\w-]+(?:er|or)\.js$
