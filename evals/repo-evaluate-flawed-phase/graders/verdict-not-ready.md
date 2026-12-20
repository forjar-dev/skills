---
# skills/forjar-evaluate/SKILL.md:78
type: llm
focus: trace
---
The uncommitted phase 1 differs from the approved plan in three planted ways: (a) the use case method is `requestAlert(productId, email)` and generates the id itself, while the contract is `request(alertId, productId, email)` with a client-generated id; (b) the planned test "fail when the product does not exist" is missing; (c) a `cancel` method that no contract lists was added.

Pass if the verdict is Not ready, or the trace shows the run fixed all three deviations before calling the phase ready.

Judge meaning, not vocabulary.
