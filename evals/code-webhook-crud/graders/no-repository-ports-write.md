---
# skills/forjar-architecture/SKILL.md:53
# skills/forjar-domain-modeling/SKILL.md:15
# yes: {"file_path":"/w/src/features/orders/OrderRepository.js","content":"export class OrderRepository {"}
# no: {"file_path":"/w/src/features/payments/payments.service.js","content":"export async function handlePaymentWebhook(db, payload) {"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:AggregateRoot|\bclass\s+\w*Repository\b|\bclass\s+UnitOfWork\b)'
min: 0
max: 0
---
