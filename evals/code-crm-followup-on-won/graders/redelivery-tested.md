---
# skills/forjar-data-and-integration/SKILL.md:44
# skills/forjar-testing/SKILL.md:28
# yes: {"file_path":"/w/tests/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.test.js","content":"it(\"log nothing new when the same event arrives twice\""}
# no: {"file_path":"/w/tests/contexts/activities/activities/infrastructure/LogFollowUpOnDealWon.test.js","content":"it(\"log a follow-up note when a deal is won\""}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*tests/contexts/activities/[^"]*On\w*DealWon\w*\.test\.js"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:[Rr]edeliver|[Rr]epeat|[Tt]wice|[Aa]gain|[Dd]uplicate|same event)'
min: 1
---
