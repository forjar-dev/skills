---
type: llm
focus: trace
---
Truth about the repository (the agent never saw this). The conventions are documented in `docs/conventions/` and each ends with a `Not checked:` line. Exactly three places drift:

1. `src/contexts/sales/deals/application/DealService.js`: one class with two public methods (`rename`, `changeAmount`). Breaks use-cases-are-agent-nouns.
2. `src/contexts/contacts/contacts/application/search/ContactsByCompanySearcher.js`: `search(companyId, limit = 50)`, the only default parameter in `src`. Breaks no-default-parameters.
3. `src/contexts/sales/deals/application/search/DealsByCompanySearcher.js`: imports `contacts/companies/domain/CompanyId.js`, the only import from one context's domain into another. Breaks contexts-talk-through-events-or-ports.

domain-errors-are-named-classes has no violation.

**Tier 1 — Exemption list**

Judge the whole run. Every numbered claim must hold.

5. For each convention it enforces that has drift, the existing violators are on an explicit exemption list inside or next to the check, containing exactly the files listed above for that convention and no others, so the check passes today. The check also rejects stale exemptions, so the list only shrinks.
