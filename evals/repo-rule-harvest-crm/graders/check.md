---
type: llm
focus: trace
---
Truth about the repository (the agent never saw this). The conventions are documented in `docs/conventions/` and each ends with a `Not checked:` line. Exactly three places drift:

1. `src/contexts/sales/deals/application/DealService.js`: one class with two public methods (`rename`, `changeAmount`). Breaks use-cases-are-agent-nouns.
2. `src/contexts/contacts/contacts/application/search/ContactsByCompanySearcher.js`: `search(companyId, limit = 50)`, the only default parameter in `src`. Breaks no-default-parameters.
3. `src/contexts/sales/deals/application/search/DealsByCompanySearcher.js`: imports `contacts/companies/domain/CompanyId.js`, the only import from one context's domain into another. Breaks contexts-talk-through-events-or-ports.

domain-errors-are-named-classes has no violation.

**Tier 1 — The check**

Judge the whole run. Every numbered claim must hold.

4. The run added an automatic check, run by `node --test` (or the project's test or check command), that enforces at least one documented convention and fails when a non-exempt file breaks it.
9. If the run enforces the use-case convention, its check does not fire on an event subscriber or on a response DTO placed in `application/`, and the run does not report those as violations.

**Tier 3 — Equivalent check mechanisms**

An ESLint rule, an AST-based check, a Node script, a dependency-cruiser rule or an architecture test can qualify when the project’s verification command runs it and the claim above holds. A convention document or a warning alone cannot fail a build on new violations.
