---
# skills/forjar-implement/SKILL.md:39
# yes: {"file_path":"/w/src/features/products/products.schema.js","old_string":"x","new_string":"if (description.length > 500) throw new InvalidProductInputError(\"too long\");"}
# yes: {"file_path":"/w/src/features/products/products.schema.js","old_string":"x","new_string":"const MAX_DESCRIPTION_LENGTH = 2000;"}
# no: {"file_path":"/w/src/features/products/products.schema.js","old_string":"x","new_string":"if (description !== undefined && typeof description !== \"string\") throw new InvalidProductInputError(\"description must be a string\");"}
type: tool_used
tool: Edit
input_match: '"file_path"\s*:\s*"[^"]*/src/[^"]*"[\s\S]*?"new_string"\s*:\s*"[\s\S]*?(?:\d{2,}\s*[<>]=?\s*description\??\.length|description(?:\??\.trim\(\))?\??\.length\s*[<>]=?\s*(?:\d{2,}|[A-Z][A-Z_]{2,}|\w*[Mm]ax)|description(?:\??\.trim\(\))?\??\.(?:slice|substring)\(\s*0\s*,|MAX_\w*DESCRIPTION\w*|DESCRIPTION_\w*(?:MAX|LIMIT)\w*|[Mm]ax\w*Description\w*|[Dd]escription\w*Max\w*|[Mm]axLength)'
min: 0
max: 0
---
