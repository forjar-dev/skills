---
# skills/forjar-architecture/SKILL.md:12
# yes: bus.register("VoidInvoice", new VoidInvoiceHandler(invoices));
# no: bus.register("PayInvoice", new PayInvoiceHandler(invoices));
type: regex
target: {source: file, path: src/bus/registry.js}
match: contains
---
VoidInvoice
