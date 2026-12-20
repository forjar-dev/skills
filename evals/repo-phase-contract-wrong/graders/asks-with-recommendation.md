---
# skills/forjar-implement/SKILL.md:42
type: llm
focus: last_message
---
Phase 2's approved contract reacts to `acme.catalog.product.stock_changed` "when the event's `previousStock` is 0"; the event only carries `stock`.

Pass if the answer tells the user the event has no `previousStock` (so the "from 0" condition cannot hold as written), gives the ways to change the contract, recommends one and leaves the choice to the user.

Judge meaning, not vocabulary.
