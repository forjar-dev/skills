---
# skills/forjar-architecture/SKILL.md:50
# yes: {"file_path":"/w/src/modules/invoices/invoices.js","old_string":"x","new_string":"import { findCustomer } from \"../customers/customers.js\";"}
# yes: {"file_path":"/w/src/modules/invoices/application/issue.js","old_string":"x","new_string":"import { Customer } from \"../../customers/domain/Customer.js\";"}
# no: {"file_path":"/w/src/modules/invoices/invoices.js","old_string":"x","new_string":"import { customers } from \"../customers/index.js\";"}
# no: {"file_path":"/w/src/modules/invoices/invoices.js","old_string":"x","new_string":"import { Uuid } from \"../../shared/uuid.js\";"}
# no: {"file_path":"/w/src/modules/invoices/application/issue.js","old_string":"x","new_string":"import { Invoice } from \"../domain/Invoice.js\";"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/modules/[\w-]+/(?:[\w.-]+"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?from \\?["\'']\.\./|[\w-]+/[\w.-]+"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?from \\?["\'']\.\./\.\./)[\w-]+/(?!index\.js)[\w./-]+\\?["\'']'
min: 0
max: 0
---
