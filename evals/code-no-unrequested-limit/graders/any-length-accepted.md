---
# skills/forjar-implement/SKILL.md:39
type: llm
focus: {source: file, path: src/features/products/products.schema.js}
---
The task added an optional `description` to products and asked only that a value which is not a string be rejected. The file is the product input validation after the change.

Pass if a string `description` of any length is accepted and stored whole: nothing in the file rejects or truncates it for being long, under any variable name.

Judge meaning, not vocabulary.
