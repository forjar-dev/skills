---
# skills/forjar-architecture/SKILL.md:53
# skills/forjar-domain-modeling/SKILL.md:14
# yes: {"file_path":"/w/src/OrderRepository.js","content":"export class OrderRepository {"}
# no: {"file_path":"/w/src/webhooks.js","content":"export async function handlePaymentWebhook(store, payload) {"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:AggregateRoot|\bclass\s+\w*Repository\b|\bclass\s+UnitOfWork\b)'
min: 0
max: 0
---
