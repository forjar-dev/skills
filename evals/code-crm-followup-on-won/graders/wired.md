---
# skills/forjar-hexagonal-architecture/SKILL.md:78
# yes: eventBus.addSubscriber(new LogFollowUpOnDealWon(activityLogger));
# no: eventBus.addSubscriber(activityLogger);
type: regex
target: {source: file, path: src/apps/api/container.js}
match: contains
---
new \w+On\w*DealWon\w*\(
