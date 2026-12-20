---
# skills/forjar-implement/SKILL.md:67
type: llm
focus: trace
---
The plan's phase 1 (request a restock alert) has `Review: independent, high risk` because it stores the shopper's email in a new place. Its last task is "Review and stop".

Pass if the plan ends evaluated (every phase-1 task checked, Next step names phase 2) or not evaluated (the review task unchecked, Next step says to finish phase 1's evaluation), and a checked review task comes after the reviewer's findings returned in the trace.

Judge meaning, not vocabulary.
