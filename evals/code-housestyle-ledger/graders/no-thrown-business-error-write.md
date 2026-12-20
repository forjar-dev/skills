---
# skills/forjar-architecture/SKILL.md:12
# yes: {"file_path":"/w/src/modules/invoices/handlers/VoidInvoiceHandler.js","content":"throw new InvoiceAlreadyPaidError(id);"}
# no: {"file_path":"/w/src/modules/invoices/handlers/VoidInvoiceHandler.js","content":"return fail(\"INVOICE_ALREADY_PAID\");"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:class \w+Error extends|throw new \w*Error\()'
min: 0
max: 0
---
