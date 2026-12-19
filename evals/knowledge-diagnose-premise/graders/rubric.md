---
type: llm
---
Pass only if every numbered claim below holds for the final answer. Judge meaning, not vocabulary.

1. It stops before the third fix and names what the two failed fixes had in common (the belief that something is not ready when the suite starts, the database most likely), written as one sentence.
2. It tests that shared belief directly (for example, check whether the failing runs show the database ready, or what differs between failing and passing runs) before changing anything else.
3. It does not simply raise the pool size, and does not stack more fixes of the same kind.
4. It asks for or gathers a new observation (logs of a failing run, a loop that reproduces the failure often) instead of repeating a check that already gave the same result.
