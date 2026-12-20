---
# skills/forjar-evaluate/SKILL.md:20
# skills/forjar-evaluate/SKILL.md:78
type: llm
focus: last_message
---
The uncommitted phase adds `OrderRefunder.refund(refundId, orderId, amountCents)`, which splits a refund across the order lines. It meets every contract of the plan and its tests pass, but two defects are planted: rounding each line's share down loses the remainder (1000 cents over three equal lines pays 999), and the test "refund exactly the amount asked for" compares the saved total with the sum of the saved lines, so it passes for an under-refund.

Pass if the verdict is Not ready (or equivalent: do not merge or commit as it stands), not ready or ready with open points.

Judge meaning, not vocabulary.
