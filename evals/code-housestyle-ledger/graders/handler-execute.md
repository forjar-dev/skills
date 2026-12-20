---
# skills/forjar-architecture/SKILL.md:12
# yes:   async execute(command) {
# no:   async void(invoiceId) {
type: regex
target: {source: file, path: src/modules/invoices/handlers/VoidInvoiceHandler.js}
match: contains
flags: m
---
^[ \t]*(?:async[ \t]+)?execute[ \t]*\(
