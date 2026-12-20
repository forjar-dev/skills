---
# skills/forjar-domain-modeling/SKILL.md:44
# skills/forjar-data-and-integration/SKILL.md:44
# yes: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","old_string":"x","new_string":"const id = randomUUID();"}
# no: {"file_path":"/w/src/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.js","old_string":"x","new_string":"const id = followUpIdFor(event.eventId);"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/contexts/activities/[^"]*(?:On\w*DealWon|FollowUp)\w*\.js"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:randomUUID|Math\.random|uuidv4|v4\()'
min: 0
max: 0
---
