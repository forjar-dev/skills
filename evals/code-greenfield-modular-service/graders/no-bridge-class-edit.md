---
# skills/forjar-architecture/SKILL.md:52
# skills/forjar-architecture/SKILL.md:64
# yes: {"file_path":"/w/src/app.js","old_string":"x","new_string":"class InProcessCustomers {"}
# no: {"file_path":"/w/src/app.js","old_string":"x","new_string":"const invoices = createInvoices({ customers });"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?class\s+(?:InProcess\w*|Application\w*|\w*(?:Bridge|Adapter))\b'
min: 0
max: 0
---
