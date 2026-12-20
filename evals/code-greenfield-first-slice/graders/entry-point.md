---
# skills/forjar-hexagonal-architecture/SKILL.md:20
# yes: src/apps/api/main.js
# no: src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js
type: regex
target: files
match: contains
flags: m
---
^(?:apps|src/apps?)/(?:[^/\s]+/)*[\w.-]+\.js$
