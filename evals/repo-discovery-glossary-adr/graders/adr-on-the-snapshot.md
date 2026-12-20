---
# skills/forjar-discovery/SKILL.md:64
# yes: {"file_path":"/w/docs/adr/0001-deal-keeps-company-name.md","content":"A deal keeps a copy of the company name"}
# no: {"file_path":"/w/docs/adr/0001-company-word.md","content":"We say company everywhere"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*docs/adr/[^"]*\.md"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:renam|snapshot|cop(?:y|ied))'
min: 1
---
