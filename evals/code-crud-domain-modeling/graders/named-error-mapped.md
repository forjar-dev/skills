---
# skills/forjar-domain-modeling/SKILL.md:68
# skills/forjar-domain-modeling/SKILL.md:71
# yes: [CreditExposureExceededError.name, 422],
# no: [OrderAlreadyExistsError.name, 409],
type: regex
target: {source: file, path: src/app.js}
match: contains
---
\w*(?:Credit|Exposure)\w*Error
