---
# skills/forjar-testing/SKILL.md:8
# yes: test/invoices/void-invoice.test.js
# no: tests/contexts/invoices/InvoiceVoider.test.js
type: regex
target: files
match: contains
flags: m
---
^test/\S*[Vv]oid\S*\.test\.js$
