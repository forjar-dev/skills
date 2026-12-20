---
# skills/forjar-domain-modeling/SKILL.md:68
# skills/forjar-domain-modeling/SKILL.md:71
# yes: [OrderAlreadyPaidError, 409],
# no: [OrderAlreadyPlacedError, 409],
type: regex
target: {source: file, path: src/apps/api/ErrorStatusMapper.js}
match: contains
---
\w*(?:AlreadyPaid|PaidOrder|PaymentConflict|DuplicatePayment|OrderPaid|AlreadyCompleted)\w*Error
