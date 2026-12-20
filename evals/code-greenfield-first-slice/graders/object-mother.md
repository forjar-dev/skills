---
# skills/forjar-testing/SKILL.md:85
# yes: tests/contexts/catalog/restock-alerts/domain/RestockAlertMother.js
# no: tests/contexts/catalog/restock-alerts/domain/MockRestockAlertRepository.js
type: regex
target: files
match: contains
flags: m
---
^tests/(?:[\w-]+/)*[\w-]+(?:Mother|-mother)\.js$
