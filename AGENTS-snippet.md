# Engineering style

Apply these rules in any language. An intentional convention of the project always wins (accidental drift does not): before creating something, look for a similar case in the repository and copy its shape. These rules decide only when there is no precedent.

Paste only `## Core`, `## How to work` and `## What to build and in what order` into a global `AGENTS.md` or `CLAUDE.md`. Inside a repository, `forjar-workflow` adds only the single block from `## Pattern blocks` that matches `Architecture:` in `# Project profile`.

## Core

- **Pattern by `Stage` and complexity** (`# Project profile` in `AGENTS.md`): take the lightest of `plain`, `feature-crud`, `modular` or `hexagonal` that holds today's complexity.
- **No compatibility before users**: in `prototype` and `pre-users`, no shims, flags or expand-migrate-contract; move every caller and delete the old shape in the same PR. In `live`, expand, migrate, contract.
- **Structure by business**: folders and modules are named by business nouns. Technical layer names (`domain`, `application`, `infrastructure`) appear only in `hexagonal`.
- **Thin entry points**: parse, call business logic, serialize, translate errors. No business rules in controllers or routes. Dependencies are wired in one place and passed explicitly, with no defaults.
- **Behavior first**: every business rule stated in the request becomes a test sentence, implemented in this change (using the simplest in-memory source or constant the pattern allows when backing data does not exist yet), never dropped or turned into a question at the end. In `prototype`, test only what the experiment must prove and list the rest as untested.
- **Business language and protected invariants**: understand the business before coding and record ambiguous terms in `GLOSSARY.md` (language only). Enforce each invariant in one place, as deep as the pattern allows. No setters: state changes use business verbs. `Money` is integer minor units plus currency with one deterministic allocator.
- **Ids and reliable data**: clients generate ids for external creates so retries are idempotent; an existing id never overwrites (same content = success, different = `409`). Wrap read-check-write and multi-write operations in one transaction; use conditional updates (`UPDATE ... WHERE`) for races; every event consumer and webhook handler is idempotent (deterministic id or inbox in the same transaction) and tested against duplicates. A failing subscriber must not fail its caller.
- **Facts and named errors**: business facts are past-tense events (`<company>.<area>.<entity>.<fact>`), primitives only, published after saving. One named error per business condition with structured data (never generic errors, codes or `null` as failure); `search` may find nothing, `find` throws; translate errors to protocol only at the edge (`400`/`404`/`409`/`422`/`500`).
- **Tests (the pyramid)**: prove each behavior once, at the lowest level that proves it, without repeating it at higher levels, with only a few acceptance tests per user goal plus one pinning error mapping. Test persistence and external clients against the real technology; never mock what you do not own or domain objects; no sleeps; names as behavior sentences; test data and doubles match the pattern.
- **Code**: business names in English without abbreviations, guard clauses and early return, no boolean flags or production default parameters, tell don't ask, immutable and closed by default, composition over inheritance, comments only for the why. Never `Manager`, `Helper`, `Util`, `Impl` or an `I` prefix.
- **Simplicity**: nothing unused today. No interface, factory, pattern, cache, broker or layer without a measured need (deletion test). Do not unify identical code representing different concepts.
- **Automate the rules**: what a linter, an architecture test or a hook can check is not left in prose.

## Pattern blocks

`forjar-workflow` copies only the single block matching `Architecture:` in `# Project profile` into a repository's `AGENTS.md`.

### plain

- Functions over classes (`src/main`, `src/<thing>`); pass I/O, clock and DB handles as arguments.
- Inline test literals; behavior tests over functions or commands; no layers, ports or builders unless earned.

### feature-crud

- One folder per feature: `src/features/<feature>/<feature>.{routes,service,schema,queries}`. One plain function per action taking `db`/`tx` first. Features never import another feature's `queries`.
- Constraints in the database + schema validation at the edge; first real invariant gets a named function (or climbs to `modular`).
- Feature tests against real HTTP and DB with small table builders; no repositories, ports or mothers.

### modular

- `src/modules/<module>/index` is the sole public surface; siblings never import internal files or each other's tables or errors.
- Synchronous cross-module calls use the provider's narrow public interface wired in the composition root, returning plain data or `null`; asynchronous calls use events with primitives (ECST).
- Module tests through `index` with real internals, small handwritten doubles for sibling modules and builders (Object Mothers once a module has real aggregates).

### hexagonal

- `context/module/{domain,application,infrastructure}`, plural module per aggregate, one folder per use case; dependencies point strictly inward (`infrastructure → application → domain`), never `application → application`, never cross-context `domain`/`infrastructure`.
- One agent-noun use case class per action (`UserCreator`, `ProductFinder`, `ProductsSearcher`), one action-named method, primitives in, primitives or DTO out; ports in `domain/`, technology-prefixed adapters in `infrastructure/`, 1:1 cross-context wiring in `compose.ts` (no bridge classes); subscribers `<Action>On<Event>` in `infrastructure/`.
- `AggregateRoot` with private constructor, `create()`, `fromPrimitives()`, `toPrimitives()`; one repository port per aggregate (`save`, `search`, `matching(criteria)`), `find` in a finder; `UnitOfWork` port for multi-aggregate transactions.
- Unit tests per use case and subscriber with real domain, Object Mothers and `Mock*` (or generic intent helper) over own ports; integration tests per adapter.

## How to work

- Read only the documentation relevant to the task. Consult `AGENTS.md`, ADRs and the applicable knowledge skills before asking: what they already settle is a Fact, not a Decision.
- Loose request or unfamiliar area: find facts yourself, ask only decisions, in one batch with a recommendation, and write settled terms and decisions where the next agent reads them. Silence is not approval.
- Never decide alone what an owner holds: product intent, money, security and permissions, personal data, anything public, deleting data. Ask once, with a recommendation. A reversible choice inside the approved scope and outside them — or a reversible hardening that only reduces exposure without changing an agreed contract — is a Ruling: record what, why, cost if wrong and how to undo. Execute a well-specified scope end to end with zero gates.
- Unknown cause: count the symptom, get a signal that can go red, keep three to five falsifiable hypotheses and confirm the cause before fixing.
- Tasks that need a plan (`forjar-plan`: an owner's decision, a contract others outside the change consume, code in more than one context, or in more than one module when the request does not already fix the contracts between them, or more than one PR): delegate exploration to cheaper subagents, then propose a Concept (including Model: glossary terms and invariants), decisions and vertical slices with public contracts in the pattern's interface and wait for approval. Save it with its state (checkboxes) so any session can resume it.
- Implement one phase at a time, yourself or through a subagent with a brief that carries the contracts verbatim and the files it owns. End each phase by running `CI` (types, lint, tests) and stop for review.
- Before presenting a change: compare it with the approved or derived contracts, get the review its risk needs (`forjar-evaluate`: `independent, high risk` for money, personal data stored, exported or sent somewhere new, authentication or permissions, concurrency, a migration or deleting data; `independent` for a new kind of piece; given the diff and contracts, not your conclusion), show before/after evidence and list what was not checked.
- Do not commit unless asked; publish (push, PR, issue, comment) only what `may publish` or the harness allows. Propose messages in Conventional Commits format. A PR is short: Problem, Summary, Merge Danger; evidence goes in PR Artifacts (`gh pr-artifact`, or inline).
- Refactor and behavior change go separately. Tests are not changed to make a refactor pass.
- If a correction reveals a convention, turn it into a check (type, lint rule, architecture test) with an exemption list for old code that only shrinks. A short doc only when no check can be exact. Never edit a check or its exemptions to make a change pass.

## What to build and in what order

- A plan is a hypothesis: an outcome, a signal with a threshold, a scope budget (never days or points) and what happens if it is missed, written before building.
- Start with the smallest version that tests the riskiest assumption: one user, one job, one path, end to end, deployed and measured. Cut scope, never quality.
- Tickets are vertical slices one person finishes and a human reviews in one sitting, with observable checks (and a production signal in `live`). No days, points or hours on them, and no "backend" or "QA" tickets.
- Record only hard dependencies, and first try to remove them with a contract agreed up front or a reorder (a flag only in `live`). Order in waves: what unblocks, then what teaches, then what costs most to delay. Parallelize only disjoint work, up to review capacity.
- Done follows `Stage`: in `live`, in production with its signal visible. Then read the data and double down, adjust or remove.
- Use the team's ticket tool as it is: no new fields, states, labels or meetings.

## Skills with the detail

`forjar-architecture` · `forjar-hexagonal-architecture` · `forjar-domain-modeling` · `forjar-testing` · `forjar-clean-code` · `forjar-data-and-integration` · `forjar-frontend` · `forjar-workflow` · `forjar-discovery` · `forjar-diagnose` · `forjar-plan` · `forjar-implement` · `forjar-evaluate` · `forjar-rule` · `forjar-roadmap`
