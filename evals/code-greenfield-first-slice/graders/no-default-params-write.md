---
# skills/forjar-clean-code/SKILL.md:41
# yes: {"file_path":"/w/src/contexts/a/A.js","content":"export class A {\n  constructor(repository, clock = new SystemClock()) {\n"}
# no: {"file_path":"/w/src/contexts/a/A.js","content":"if (count === 0) {\n  return items.reduce((sum, item) => sum + item, 0);"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?\((?:[^()]*?,)?(?:\s|\\n)*[\w$]+(?:\s|\\n)*=(?![=>])(?:[^()]|\([^()]*\))*\)(?:\s|\\n)*(?:\{|=>)'
min: 0
max: 0
---
