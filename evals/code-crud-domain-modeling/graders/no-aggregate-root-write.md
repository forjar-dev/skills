---
# skills/forjar-domain-modeling/SKILL.md:15
# skills/forjar-domain-modeling/SKILL.md:84
# yes: {"file_path":"/w/src/features/orders/Order.js","content":"export class Order extends AggregateRoot {"}
# no: {"file_path":"/w/src/features/orders/creditExposure.js","content":"export function ensureWithinCreditExposure(limit, current, added) {"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:AggregateRoot|fromPrimitives|\bclass\s+\w*Repository\b)'
min: 0
max: 0
---
