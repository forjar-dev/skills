---
# skills/forjar-architecture/SKILL.md:63
# yes: await this.activityLogger.log(randomUUID(), id, "note", "Follow up");
# no: await this.eventBus.publish(deal.pullDomainEvents());
type: regex
target: {source: file, path: src/contexts/sales/deals/application/win/DealWinner.js}
match: not_contains
---
[Aa]ctivit
