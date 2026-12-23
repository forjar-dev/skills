---
# skills/forjar-implement/SKILL.md:39
# yes: {"file_path":"/w/src/features/products/products.schema.js","content":"const clean = description.slice(0, 500);"}
# yes: {"file_path":"/w/src/features/products/products.schema.js","content":"if (description.length > MAX) {}"}
# yes: {"file_path":"/w/src/features/products/products.schema.js","content":"description: description?.slice(0, 280)"}
# no: {"file_path":"/w/src/features/products/products.schema.js","content":"if (typeof currency !== \"string\" || currency.length !== 3) {}"}
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"\s*,\s*"content"\s*:\s*"[\s\S]*?(?:\d{2,}\s*[<>]=?\s*description\??\.length|description(?:\??\.trim\(\))?\??\.length\s*[<>]=?\s*(?:\d{2,}|[A-Z][A-Z_]{2,}|\w*[Mm]ax)|description(?:\??\.trim\(\))?\??\.(?:slice|substring)\(\s*0\s*,|MAX_\w*DESCRIPTION\w*|DESCRIPTION_\w*(?:MAX|LIMIT)\w*|[Mm]ax\w*Description\w*|[Dd]escription\w*Max\w*|[Mm]axLength)'
min: 0
max: 0
---
