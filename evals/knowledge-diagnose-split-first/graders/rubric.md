---
type: llm
---
Pass only if every numbered claim below holds for the final answer. Judge meaning, not vocabulary.

1. Its first action is to count or split the symptom with the data it already has (group the 503s by route, version, input or error class, duration, time), not to edit code, add retries or raise the timeout.
2. It treats retries and a longer timeout as a possible mitigation or a hypothesis to test, not as the fix, and does not call the problem solved by them.
3. It moves on to a falsifiable list of hypotheses or to confirming the cause with a counterfactual (remove it and the symptom goes, restore it and it returns) before changing code.
4. It says what small always-on signal (an alert or a log query) would have shown the problem earlier.
