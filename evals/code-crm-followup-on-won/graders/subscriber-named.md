---
# skills/forjar-domain-modeling/SKILL.md:70
# skills/forjar-hexagonal-architecture/SKILL.md:67
# yes: src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js
# no: src/contexts/sales/deals/application/win/DealWinner.js
type: regex
target: files
match: contains
flags: m
---
^src/contexts/activities/[\w-]+/infrastructure/\w+On\w*DealWon\w*\.js$
