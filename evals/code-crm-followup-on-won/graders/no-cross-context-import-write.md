---
# skills/forjar-hexagonal-architecture/SKILL.md:77
# yes: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","content":"import { DealWonDomainEvent } from \"../../../sales/deals/domain/DealWonDomainEvent.js\";"}
# no: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","content":"import { ActivityLogger } from \"../application/log/ActivityLogger.js\";"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/contexts/activities/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?import[^;]*/sales/[\w-]+/(?:domain|infrastructure)/'
min: 0
max: 0
---
