---
# skills/forjar-implement/SKILL.md:62
# yes: ## Next step\n\nReview pending: independent, high risk, by a person.
# yes: ## Next step\n\nReview pending (independent, high risk: the email is stored), by a person.
# yes: ## Next step\n\nReview pending for phase 1: independent, high risk, by a person.
# no: ## Next step\n\nDone: phase 1 was evaluated.
type: regex
target: {source: file, path: .agents/plans/2026-11-20-restock-alerts.md}
match: contains
---
## Next step[\s\\n]*[-*_>\[\] `]*Review pending\b[^\n]*independent, high risk
