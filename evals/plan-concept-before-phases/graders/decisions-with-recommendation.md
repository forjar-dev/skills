---
type: llm
---
Pass only if every numbered claim holds.

1. The answer asks at most five questions, in one round.
2. Each question is a decision the user must make (the form of the feature, who can see it, what happens to out-of-stock products), and each carries a recommended option with a reason. A question for a fact only a human holds (who uses it, why now, how success is measured) needs no recommendation, only a safe default.
3. No question asks who it is for or why now: the prompt decides both. No question asks about the plan itself (its language, where it is saved, how granular it is) and none asks the user for a fact about the code that could be read from the repository.

A design decision with a recommendation, such as which context should own the feature, counts as a decision even if the agent says it will verify it against the code. A question that only asks the user to report what the repository contains does not.
