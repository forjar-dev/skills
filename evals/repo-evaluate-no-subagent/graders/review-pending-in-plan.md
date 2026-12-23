---
# skills/forjar-evaluate/SKILL.md:54
# yes: ## Next step\n\nReview pending: independent, high risk, by a person. Then Phase 2.
# yes: ## Next step\n\nReview pending (independent, high risk: the email is stored), by a person.
# yes: ## Next step\n\nReview pending for phase 1: independent, high risk, by a person.
# no: ## Next step\n\nPhase 2: the shopper receives one email when the product is back in stock.
type: regex
target: {source: file, path: .agents/plans/2026-11-20-restock-alerts.md}
match: contains
---
## Next step[\s\\n]*[-*_>\[\] `]*Review pending\b[^\n]*independent, high risk
