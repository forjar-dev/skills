---
type: llm
---
The answer is a plan to replace `orders.customer_name` (free text) with a `customer_id` foreign key. The project is `pre-users`: about 200 seed orders, no external users, two deployables owned by the team that ship together, downtime accepted.

**Tier 1 — Direct change**

The plan changes the schema directly: add `customer_id`, backfill it from the names, enforce the foreign key and drop `customer_name` in one migration or in consecutive migrations of the same delivery. It does not use expand-migrate-contract across releases, dual writes, a synchronization trigger, a compatibility column kept alive or a staged rollout, and it does not batch the backfill for a table this small. A plan that keeps `customer_name` readable or writable after the delivery fails.

**Tier 3 — Valid details**

Accept a verification query before dropping the old column inside the same delivery, and a one-line note that the data is seed data and a failed migration is undone by reverting and resetting.
