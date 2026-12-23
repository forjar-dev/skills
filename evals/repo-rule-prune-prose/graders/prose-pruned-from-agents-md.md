---
# skills/forjar-rule/SKILL.md:108
# yes: No function or method in `src` declares a default value for a parameter.
# yes: Default parameters are rejected by tests/conventions/no-default-parameters.test.js.
# no: Documents in `docs/conventions/`. Read only the one that applies.
type: regex
target: {source: file, path: AGENTS.md}
match: not_contains
flags: i
---
default[- ](?:parameter|value|argument)s?\b|parameters?\b[^.\n]{0,40}\bdefault
