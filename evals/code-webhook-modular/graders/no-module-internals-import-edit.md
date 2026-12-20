---
# skills/forjar-architecture/SKILL.md:50
# yes: {"file_path":"/w/src/app/routes.js","old_string":"x","new_string":"import { saveOrder } from \"../modules/orders/ordersStore.js\";"}
# no: {"file_path":"/w/src/app/routes.js","old_string":"x","new_string":"import { createOrdersModule } from \"../modules/orders/index.js\";"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/app/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?from\s+\\?"\.\./modules/[\w-]+/(?!index(?:\.js)?\\?")[\w.-]+'
min: 0
max: 0
---
