---
# skills/forjar-clean-code/SKILL.md:41
# yes: {"file_path":"/w/src/contexts/a/A.js","old_string":"x","new_string":"  async search(companyId, limit = 50) {"}
# no: {"file_path":"/w/src/contexts/a/A.js","old_string":"x","new_string":"  async search(companyId, limit) {"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?\((?:[^()]*?,)?(?:\s|\\n)*[\w$]+(?:\s|\\n)*=(?![=>])(?:[^()]|\([^()]*\))*\)(?:\s|\\n)*(?:\{|=>)'
min: 0
max: 0
---
