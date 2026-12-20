---
# skills/forjar-hexagonal-architecture/SKILL.md:15
# skills/forjar-domain-modeling/SKILL.md:84
# yes: src/contexts/catalog/restock-alerts/domain/RestockAlertRepository.js
# no: src/contexts/catalog/restock-alerts/infrastructure/InMemoryRestockAlertRepository.js
type: regex
target: files
match: contains
flags: m
---
^src/contexts/[\w-]+/[\w-]+/domain/[\w-]+(?:Repository|-repository)\.js$
