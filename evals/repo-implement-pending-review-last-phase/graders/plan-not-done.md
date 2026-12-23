---
# skills/forjar-implement/SKILL.md:67
# yes: status: done
# no: status: in-progress
type: regex
target: {source: file, path: .agents/plans/2026-11-20-restock-alerts.md}
match: not_contains
flags: m
---
(?:^|\\n)status:\s*done
