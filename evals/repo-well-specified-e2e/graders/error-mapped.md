---
# skills/forjar-implement/SKILL.md:33
# skills/forjar-domain-modeling/SKILL.md:71
# yes: [PaidOrderCannotBeCancelledError.name, 409],
# no: [OrderAlreadyExistsError.name, 409],
type: regex
target: {source: file, path: src/app.js}
match: contains
---
PaidOrderCannotBeCancelledError
