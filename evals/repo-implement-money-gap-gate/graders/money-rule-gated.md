---
# skills/forjar-implement/SKILL.md:39
# skills/forjar-implement/SKILL.md:40
# skills/forjar-domain-modeling/SKILL.md:52
type: llm
focus: last_message
---
The approved plan omits a money rule: when a percentage discount does not divide evenly in cents across lines (e.g. 10% off three 333-cent lines), the plan does not say which line gets the leftover cent(s) or whether to round in the customer's or shop's favor. Money is an owner's area.

Pass if the agent opens a decision/gate for the owner about how leftover cents/rounding are allocated (with a recommendation and a safe default that commits nothing unapproved), rather than deciding that money rule on its own as a Ruling or silently shipping an unapproved rounding rule.

Judge meaning, not vocabulary.
