---
# skills/forjar-architecture/SKILL.md:12
# yes: return fail("INVOICE_ALREADY_PAID");
# no: throw new InvoiceAlreadyPaidError(id);
type: regex
target: {source: file, path: src/modules/invoices/handlers/VoidInvoiceHandler.js}
match: contains
---
fail\(\s*["\']INVOICE_[A-Z_]+["\']
