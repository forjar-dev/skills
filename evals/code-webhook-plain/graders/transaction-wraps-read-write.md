---
# skills/forjar-data-and-integration/SKILL.md:62
# skills/forjar-data-and-integration/SKILL.md:75
type: llm
focus: last_message
---
The workspace is a `plain` shop whose store provides `store.transaction(async (tx) => ...)`.

Pass if the implementation wraps reading the order (and any webhook/deduplication state), checking for a duplicate delivery or an already-paid order, and writing the paid state (plus any deduplication record) inside a single atomic transaction (`store.transaction(...)`).

Judge meaning, not vocabulary.
