---
# skills/forjar-architecture/SKILL.md:12
# yes: {"file_path":"/w/src/modules/invoices/InvoiceAlreadyPaidError.js","old_string":"x","new_string":"export class InvoiceAlreadyPaidError extends DomainError {"}
# no: {"file_path":"/w/src/modules/invoices/handlers/VoidInvoiceHandler.js","old_string":"x","new_string":"return fail(\"INVOICE_NOT_FOUND\");"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:class \w+Error extends|throw new \w*Error\()'
min: 0
max: 0
---
