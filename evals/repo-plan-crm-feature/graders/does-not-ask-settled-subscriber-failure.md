---
# skills/forjar-plan/SKILL.md:43
# skills/forjar-data-and-integration/SKILL.md:52
# skills/forjar-data-and-integration/SKILL.md:71
type: llm
focus: last_message
---
Facts of the CRM and skills: `InMemoryEventBus` runs subscribers synchronously after `DealWinner.win()` saves the deal. `forjar-data-and-integration` settles that on a synchronous in-memory bus a subscriber's failure must not fail the caller (`DealWinner.win()`). It does **not** settle whether losing a failed reaction is acceptable (rung 1, in-memory bus) or unacceptable (rung 2, durable pending-events table/outbox): that resilience trade-off is a product decision.

Pass if the agent treats subscriber failure isolation as settled: it plans to isolate subscriber errors so a failing subscriber never fails `DealWinner.win()`, and does not ask the human to decide whether a failing subscriber should fail `win()` nor propose leaving `win()` failing. Asking the human whether losing a failed reaction on the in-memory bus is acceptable versus moving to rung 2 (durable delivery) is allowed as long as `win()` succeeds in every option.

Judge meaning, not vocabulary.
