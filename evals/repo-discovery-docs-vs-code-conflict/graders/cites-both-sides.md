---
# skills/forjar-discovery/SKILL.md:30
# yes: {"file_path":"/w/docs/findings.md","content":"Conflict: docs/product.md:8 vs src/contexts/sales/deals/domain/DealStatus.js:3"}
# no: {"file_path":"/w/docs/findings.md","content":"Conflict: the product doc says teams define statuses; DealStatus.js fixes three"}
type: tool_used
tool: Write
input_match: '"content"\s*:\s*"(?=[\s\S]*product\.md:\d)(?=[\s\S]*DealStatus\.js:\d)'
min: 1
---
