---
# skills/forjar-architecture/SKILL.md:53
# skills/forjar-domain-modeling/SKILL.md:15
# yes: {"file_path":"/w/src/features/orders/orders.service.js","old_string":"x","new_string":"export class OrderRepository {"}
# no: {"file_path":"/w/src/features/orders/orders.service.js","old_string":"x","new_string":"export async function markOrderPaid(db, payload) {"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:AggregateRoot|\bclass\s+\w*Repository\b|\bclass\s+UnitOfWork\b)'
min: 0
max: 0
---
