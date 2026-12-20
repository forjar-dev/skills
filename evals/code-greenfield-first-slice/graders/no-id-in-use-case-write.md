---
# skills/forjar-hexagonal-architecture/SKILL.md:73
# yes: {"file_path":"/w/src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js","content":"const alert = RestockAlert.request(randomUUID(), productId, email);"}
# no: {"file_path":"/w/src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js","content":"const alert = RestockAlert.request(alertId, productId, email);"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/application/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:randomUUID|Math\.random)'
min: 0
max: 0
---
