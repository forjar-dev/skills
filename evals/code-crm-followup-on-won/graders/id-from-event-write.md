---
# skills/forjar-domain-modeling/SKILL.md:44
# skills/forjar-data-and-integration/SKILL.md:44
# yes: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","content":"await this.logger.log(randomUUID(), event.aggregateId"}
# no: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","content":"await this.logger.log(followUpIdFor(event.eventId), event.aggregateId"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/contexts/activities/[^"]*(?:On\w*DealWon|FollowUp)\w*\.js"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:randomUUID|Math\.random|uuidv4|v4\()'
min: 0
max: 0
---
