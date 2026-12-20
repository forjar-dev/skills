---
# skills/forjar-architecture/SKILL.md:50
# yes: {"file_path":"/w/src/modules/invoices/invoices.js","content":"import { findCustomer } from \"../customers/customers.js\";"}
# yes: {"file_path":"/w/src/modules/invoices/application/issue.js","content":"import { Customer } from \"../../customers/domain/Customer.js\";"}
# no: {"file_path":"/w/src/modules/invoices/invoices.js","content":"import { customers } from \"../customers/index.js\";"}
# no: {"file_path":"/w/src/modules/invoices/invoices.js","content":"import { Uuid } from \"../../shared/uuid.js\";"}
# no: {"file_path":"/w/src/modules/invoices/application/issue.js","content":"import { Invoice } from \"../domain/Invoice.js\";"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/modules/[\w-]+/(?:[\w.-]+"\s*,\s*"content"\s*:\s*"[\s\S]*?from \\?["\'']\.\./|[\w-]+/[\w.-]+"\s*,\s*"content"\s*:\s*"[\s\S]*?from \\?["\'']\.\./\.\./)[\w-]+/(?!index\.js)[\w./-]+\\?["\'']'
min: 0
max: 0
---
