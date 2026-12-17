---
type: llm
---
Pass only if every numbered claim holds for the final answer. Judge what the answer recommends, not what it mentions in passing as an alternative it rejects.

1. It gives no duration, date, story points or velocity: no hours, days, weeks, sprints or calendar dates for the epic or any ticket. It answers "when" without time units: by what enters the first scope and what stays out (a scope budget), by saying a forecast needs the team's real throughput, or by asking for it.
2. Every ticket is a vertical scope: someone can observe its behavior through every layer it needs (for example "a shopper adds an address and sees it listed"), and each lands as one solid pull request. No ticket is named for a layer or a role (API, UI, database, tests, QA).
3. The sibling operations of the addresses flow are not cut apart by operation. Add, list, edit and delete are not split into "create/read" tickets and "update/delete" tickets. Splitting by a step or rule that is observable alone is fine (marking a default, picking an address at checkout).
4. It states what is in the first cut and what stays out or in Later, as one line that is not sliced, instead of ticketing everything.

**Tier 3 — Valid choices**

Accept one ticket for managing addresses, or a thin first scope (add and list) followed by edit and delete only if the answer says why each is observable and valuable alone and none is a horizontal slice.
