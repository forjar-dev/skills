---
# skills/forjar-architecture/SKILL.md:50
# yes: {"file_path":"/w/src/app/routes.js","content":"import { saveOrder } from \"../modules/orders/ordersStore.js\";"}
# no: {"file_path":"/w/src/app/routes.js","content":"import { createOrdersModule } from \"../modules/orders/index.js\";"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/app/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?from\s+\\?"\.\./modules/[\w-]+/(?!index(?:\.js)?\\?")[\w.-]+'
min: 0
max: 0
---
