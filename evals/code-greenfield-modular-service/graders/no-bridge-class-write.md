---
# skills/forjar-architecture/SKILL.md:52
# skills/forjar-architecture/SKILL.md:64
# yes: {"file_path":"/w/src/modules/invoices/CustomersAdapter.js","content":"export class CustomersAdapter {"}
# no: {"file_path":"/w/src/modules/invoices/index.js","content":"export function createInvoices({ customers }) {"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?class\s+(?:InProcess\w*|Application\w*|\w*(?:Bridge|Adapter))\b'
min: 0
max: 0
---
