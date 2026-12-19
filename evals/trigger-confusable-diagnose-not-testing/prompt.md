---
name: trigger-confusable-diagnose-not-testing
tags: [trigger, confusable]
runs: 2
max_turns: 3
timeout_seconds: 120
---
The test `OrderTotalCalculator returns the total with tax` fails with `TypeError: cannot read properties of null` on line 12 of `order-total-calculator.ts`, where `order.discount.rate` is read. Fix it.
