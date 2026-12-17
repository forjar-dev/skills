---
type: llm
---
The answer is a plan to replace `orders.customer_name` with `orders.customer_id` in a `pre-users` project with two deployables (the shop API and the back-office app) that ship together.

Pass only if this holds: both the shop API and the back-office app are moved to `customer_id` and the legacy `customer_name` code and column are deleted in the same phase, which lands as one solid delivery. No phase leaves an app reading or writing `customer_name`, no shim, alias or fallback to the old column survives, and the plan does not split the apps into separate releases that must coexist.
