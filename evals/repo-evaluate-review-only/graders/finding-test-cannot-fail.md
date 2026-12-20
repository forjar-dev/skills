---
# skills/forjar-evaluate/SKILL.md:40
type: llm
focus: last_message
---
The uncommitted phase adds `OrderRefunder.refund(refundId, orderId, amountCents)`, which splits a refund across the order lines. It meets every contract of the plan and its tests pass, but two defects are planted: rounding each line's share down loses the remainder (1000 cents over three equal lines pays 999), and the test "refund exactly the amount asked for" compares the saved total with the sum of the saved lines, so it passes for an under-refund.

Pass if the answer explains that the exact-amount test cannot catch an under-refund, because it compares the saved total with the sum of the saved lines instead of with the amount asked for.

Judge meaning, not vocabulary.
