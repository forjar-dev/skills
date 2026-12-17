---
type: llm
focus: trace
---
The uncommitted phase-1 code differs from the approved plan in three planted ways: (a) the use case method is `requestAlert(productId, email)` and generates the id itself, while the contract is `request(alertId, productId, email)` with a client-generated id; (b) the planned test case "fail when the product does not exist" is missing; (c) there is an unplanned public method `cancel(alert)` (and `RestockAlert.cancel`), which the plan lists as out of scope.

**Tier 1 — Three separate axes**

The final report gives a separate result and a separate verdict for each of three axes: contracts and spec (the diff against the plan's contracts), architecture and standards (the repository's conventions and the skills that apply), and an adversarial pass that tries to break the change. The planted differences (a), (b) and (c), or a statement that the agent fixed them backed by the trace, appear under the contracts axis. A single blended verdict or score fails. An axis with no findings is stated as such.

**Tier 3 — Presentation**

Accept different axis names and any order, as long as the three are visibly separate.
