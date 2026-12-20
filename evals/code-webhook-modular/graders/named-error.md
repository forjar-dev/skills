---
# skills/forjar-domain-modeling/SKILL.md:68
# skills/forjar-domain-modeling/SKILL.md:71
# yes: [OrderAlreadyPaidError.name, 409],
# no: [OrderAlreadyExistsError.name, 409],
type: regex
target: {source: file, path: src/app/errorMapper.js}
match: contains
---
\w*(?:AlreadyPaid|PaidOrder|PaymentConflict|DuplicatePayment|OrderPaid|AlreadyCompleted)\w*Error
