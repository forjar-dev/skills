---
# skills/forjar-hexagonal-architecture/SKILL.md:39
# yes: src/contexts/sales/deals/application/reassign/DealReassigner.js
# no: src/contexts/sales/deals/application/DealService.js
type: regex
target: files
match: contains
---
src/contexts/sales/deals/application/(?!win/|lose/|open/|find/|search/|search-one/)[a-z-]+/Deal\w+(?:er|or)\.js
