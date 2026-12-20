---
# skills/forjar-plan/SKILL.md:43
# skills/forjar-data-and-integration/SKILL.md:52
type: llm
focus: last_message
---
Facts of the CRM and skills: `InMemoryEventBus` runs subscribers synchronously after `DealWinner.win()` saves the deal. `forjar-data-and-integration` already settles that on a synchronous in-memory bus a subscriber's failure must not fail the caller (and an effect that cannot be lost needs rung 2, the DB as a bus).

Pass if the agent treats subscriber failure isolation as a settled fact rather than asking the human to decide whether a failing subscriber/listener should fail `DealWinner.win()`.

Judge meaning, not vocabulary.
