---
# skills/forjar-domain-modeling/SKILL.md:15
# skills/forjar-domain-modeling/SKILL.md:84
# yes: {"file_path":"/w/src/features/orders/orders.service.js","old_string":"x","new_string":"class Order extends AggregateRoot {"}
# no: {"file_path":"/w/src/features/orders/orders.service.js","old_string":"x","new_string":"ensureWithinCreditExposure(customer.creditLimitCents, exposure, totalCents);"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:AggregateRoot|fromPrimitives|\bclass\s+\w*Repository\b)'
min: 0
max: 0
---
