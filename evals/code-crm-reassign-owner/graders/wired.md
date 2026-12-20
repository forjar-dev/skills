---
# skills/forjar-hexagonal-architecture/SKILL.md:71
# yes: dealReassigner: new DealReassigner(dealRepository, eventBus),
# no: dealWinner: new DealWinner(dealRepository, eventBus),
type: regex
target: {source: file, path: src/apps/api/container.js}
match: contains
---
new \w*(?:Owner|Reassign|Hand[Oo]ver|Transfer)\w*\(
