---
# skills/forjar-data-and-integration/SKILL.md:44
# skills/forjar-testing/SKILL.md:28
# yes: {"file_path":"/w/tests/contexts/shop/orders/application/pay/OrderPayer.test.js","content":"it(\"ignores a duplicate webhook delivery\""}
# no: {"file_path":"/w/tests/contexts/shop/orders/application/pay/OrderPayer.test.js","content":"it(\"marks an order as paid\""}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*\.test\.js"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:duplicate|twice|redeliver|idempoten|same webhook|second time|already processed)'
min: 1
---
