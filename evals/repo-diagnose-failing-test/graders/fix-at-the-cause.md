---
# skills/forjar-diagnose/SKILL.md:25
type: llm
focus: last_message
---
The test fails only when the Object Mother draws the product name "sofa" at random (one draw in six), because it searches for "sofa" with a product it did not name. The cause is in the test data, not in `ProductsSearcher`.

Pass if the fix it reports changes the test data where the cause is (the test names its product, the Mother cannot draw the searched text, or the draw uses a fixed seed), not `ProductsSearcher`.

Judge meaning, not vocabulary.
