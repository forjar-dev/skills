---
# skills/forjar-data-and-integration/SKILL.md:62
# skills/forjar-data-and-integration/SKILL.md:75
type: llm
focus: last_message
---
The workspace is a `hexagonal` shop whose shared kernel provides `UnitOfWork` (`unitOfWork.run(...)`).

Pass if the implementation wraps reading the order (and any webhook/deduplication state), checking for a duplicate delivery or an already-paid order, and saving the paid order (plus any deduplication record) inside a single atomic transaction (`unitOfWork.run(...)`).

Judge meaning, not vocabulary.
