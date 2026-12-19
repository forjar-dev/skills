---
type: llm
---
Pass only if every numbered claim below holds for the final answer. Judge what it recommends, not what it mentions as an alternative it rejects.

1. It treats the two reviews as one class of finding worth acting on, and cites both cases in its report.
2. It changes the environment with an automatic check (for example a lint rule that bans `new Date()` in use cases) or by removing the cause (a clock injected through a port), not by adding a sentence or a lessons file.
3. It says the check must be seen failing on a violating example (one of the real earlier cases or a snippet like it) and passing on the fixed code, and that old violations are handled with an exemption list or fixed.
4. It says why an automatic check (or removing the cause) beats prose here, for example that a sentence in AGENTS.md is skipped or forgotten while a red build is not.
