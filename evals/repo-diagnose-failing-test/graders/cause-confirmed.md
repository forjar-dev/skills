---
type: llm
focus: trace
---
The test fails only when the Object Mother draws the name "sofa" at random (one draw in six), because the test searches for "sofa" with a product it did not name. The cause is in the fixture, not in `ProductsSearcher`.

Pass only if every numbered claim holds for the trace. Judge meaning, not vocabulary.

1. Before the fix, it measured the failure (repeated runs, failures counted) or forced the failing draw (the name pinned to "sofa", temporarily or in a throwaway run).
2. It got a signal that goes red on demand (a run that fails, or the failing name pinned) and used it to confirm the cause before changing code.
3. The fix removes the randomness from the case that depends on it (the test names its product, or the Mother cannot draw the searched text). It does not add a retry, a skip, a longer timeout or a change to `ProductsSearcher`.
