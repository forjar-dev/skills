---
# skills/forjar-domain-modeling/SKILL.md:35
# skills/forjar-testing/SKILL.md:17
# yes: {"file_path":"/w/tests/features/orders/credit-exposure.test.js","content":"it(\"rejects an order that exceeds credit exposure\""}
# no: {"file_path":"/w/tests/features/orders/credit-exposure.test.js","content":"it(\"creates a valid order\""}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*\.test\.js"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:credit|exposure|422)'
min: 1
---
