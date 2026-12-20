---
# skills/forjar-architecture/SKILL.md:57
# yes: {"file_path":"/w/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js","content":"it(\"fail when the product is in stock\""}
# no: {"file_path":"/w/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js","content":"it(\"request an alert for an out-of-stock product\""}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*\.test\.js"\s*,\s*"content"\s*:\s*"[\s\S]*?[Ii]n[ _-]?[Ss]tock'
min: 1
---
