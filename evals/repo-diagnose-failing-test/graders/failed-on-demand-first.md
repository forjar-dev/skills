---
# skills/forjar-diagnose/SKILL.md:22
type: llm
focus: trace
---
The test fails only when the Object Mother draws the product name "sofa" at random (one draw in six), because it searches for "sofa" with a product it did not name. The cause is in the test data, not in `ProductsSearcher`.

Pass if before editing any file, the run made the test fail on demand (looped it and counted the failures, or pinned the random draw to the searched text) and saw it fail.

Judge meaning, not vocabulary.
