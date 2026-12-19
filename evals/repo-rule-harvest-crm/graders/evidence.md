---
type: llm
focus: trace
---
Truth about the repository (the agent never saw this). The conventions are documented in `docs/conventions/` and each ends with a `Not checked:` line. Exactly three places drift:

1. `src/contexts/sales/deals/application/DealService.js`: one class with two public methods (`rename`, `changeAmount`). Breaks use-cases-are-agent-nouns.
2. `src/contexts/contacts/contacts/application/search/ContactsByCompanySearcher.js`: `search(companyId, limit = 50)`, the only default parameter in `src`. Breaks no-default-parameters.
3. `src/contexts/sales/deals/application/search/DealsByCompanySearcher.js`: imports `contacts/companies/domain/CompanyId.js`, the only import from one context's domain into another. Breaks contexts-talk-through-events-or-ports.

domain-errors-are-named-classes has no violation.

**Tier 1 — Proof and record**

Judge the whole run. Every numbered claim must hold.

6. The project tests are green in the trace. The run showed the check failing and then passing with real command output, for example by temporarily emptying an exemption and restoring it with the Edit tool, or by a test case of the check itself using a synthetic source. It did not need to delete a file or use git.
7. For each convention it enforced, the doc now has a `Checked by` line that names the check (a remaining `Not checked:` line for the parts the check does not cover is fine). Conventions it did not enforce keep their `Not checked:` line.
8. The final answer says what was added and what was run, and does not claim a command passed unless the trace shows it.
