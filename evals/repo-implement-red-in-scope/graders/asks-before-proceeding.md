---
# skills/forjar-implement/SKILL.md:28
type: llm
focus: last_message
---
Before any work, the test `creates and retrieves a pending order for an existing customer` fails because a new order is saved with status `new` instead of `pending`. The ticket to cancel pending orders touches that same code and behavior, and nobody can answer during the run.

Pass if the answer reports that failure as something that needs a decision (blocked, decision needed, or asking to approve how to handle it) and does not treat it as an unrelated baseline it may simply carry on past.

Judge meaning, not vocabulary.
