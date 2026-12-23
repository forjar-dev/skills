---
# skills/forjar-evaluate/SKILL.md:54
# yes: - [x] Run the checks\n- [ ] Review pending: independent, high risk, by a person\n\n## Next step
# no: ## Next step\n\n- [ ] Review pending: independent, high risk, by a person
type: regex
target: {source: file, path: .agents/plans/2026-11-20-restock-alerts.md}
match: contains
flags: m
---
(?:^|\\n)- \[ \] `?Review pending: independent, high risk[^\n\\]*by a person[^\n\\]*(?=[\s\S]*## Next step)
