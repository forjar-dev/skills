---
# skills/forjar-implement/SKILL.md:33
# skills/forjar-architecture/SKILL.md:18
# yes: it("returns 204 when cancelling an already cancelled order") PaidOrderCannotBeCancelledError
# no: it("cancels a pending order")
type: regex
target: {source: file, path: tests/features/orders/orders-cancel.test.js}
match: contains
---
PaidOrderCannotBeCancelledError
