---
name: forjar-plan
description: "Plan a change needing an owner's decision, changing an external contract, spanning contexts or modules whose contracts are still open, or taking more than one PR: validate a concept, close decisions, fix public contracts and split into vertical phases, or say it needs no plan."
---

# Plan

The plan records the concept, decisions, phases and public contracts before implementation. Its state lets someone resume the work without this conversation.

What to build and in what order across several bets is `forjar-roadmap`. This skill plans one task. Implementing it is `forjar-implement`.

## Rule zero

The project's convention wins: where plans already live, their shape and language. Look for existing plans before creating one, and copy their shape. `Stage` in the `# Project profile` of `AGENTS.md` (`forjar-workflow`) decides how much migration and rollout machinery the plan carries.

## When not to plan

A fix with its test, a rename, or any change whose shape is obvious needs no plan: say so in one line and do it. Neither does a new action, endpoint or use case inside one feature, module or context that copies a neighbor: build it and list its contracts in the report. Plan when at least one holds: it needs a decision an owner has not made, it changes a contract someone outside this change already consumes (a published event, a public endpoint, stored data, approved copy), it changes code in more than one context, or in more than one module when the request does not already fix the contracts between them, or it will not land as one PR.

## Steps

### 1. Pin the task

Done when you can state the goal in one to three sentences and what is out of scope. If the user did not say what the task is, ask. If the request is loose or the area unfamiliar, run `forjar-discovery` first; when its outcome exists, start from it. If the goal is a bet whose value is unproven ("will users want this?"), frame it with `forjar-roadmap` first.

### 2. Research the affected areas

- Read `Architecture` and `Stage` from the `# Project profile` in `AGENTS.md`, then **load** every knowledge skill relevant to this task before designing or asking questions (`forjar-architecture` for boundaries, `forjar-domain-modeling` for rules/events/glossary, `forjar-data-and-integration` for persistence/transactions/event delivery/idempotency/schema, `forjar-testing` for test strategy, `forjar-clean-code` for names, `forjar-frontend` for UI, plus `forjar-hexagonal-architecture` when `hexagonal`).
- For each affected area, identify the relevant entry points, actions or use cases, rules/entities, data access and tests following the project's pattern. Record paths, conventions, the best file to imitate and anything that contradicts the docs.
- Compare each implementation with its tests before settling a contract or convention. Name the neighboring suite that demonstrates the runner, doubles and test data.
- Read only the docs the `AGENTS.md` map points to for this task, and the area's `Domain docs` first: an ADR is precedent, the product page says what was decided.
- Before stating that something does not exist, search for it by name: a truncated listing is not evidence.

Done when you know which files the change touches, which existing feature to copy, and which conventions apply.

### 3. Concept, then interview by frontier

For a large or open change, write the **Concept** first: 4 to 6 lines with the problem, the approach, **Model** (the business terms from or for `GLOSSARY.md` and the invariants this change creates or touches), what the user will see and what is out. With a discovery outcome, its destination is the Concept, already confirmed: copy it, do not rewrite it or validate it again. Otherwise get it validated before any phase or contract. A small or closed change skips it.

If discovery already asked, ask only what its answers turned into a new contract question. Owners and run modes: `forjar-workflow/resources/decisions.md`. Then ask once, one round of at most five questions, split by who can answer:

- **Facts** (what the code does, what a library supports, what exists, and what `AGENTS.md`, an ADR or the knowledge skills already settle) are the agent's job: read, search, load the relevant knowledge skills or run. Never ask a human what reading, running or the skills already answer; a fact only a human holds (who uses it, what exists outside the repo) is asked once, with a safe default.
- **Decisions** (a product choice, an unsettled boundary or contract, a wording, or anything in an owner's area not already settled by `AGENTS.md`, an ADR or the knowledge skills) are the human's: one per question, with a recommended option and a reason. Ask only what changes a contract or a phase; treat defaults already settled by `AGENTS.md`, ADRs or the knowledge skills (delivery semantics, `Stage` rules, pattern conventions) as Facts and state them, never as Decisions. Never ask about the plan itself (language, location, granularity): decide that and say what you chose.
- **Empirical doubts** (will this API accept it, is this fast enough) are neither: run a cheap probe or prototype, throw it away, and record the answer under Decisions.

While a decision changes a contract or the order of delivery, present the open questions on their own, then the phases once they are settled. In an asynchronous run (`forjar-workflow/resources/decisions.md`), send it all as one message instead: the Concept, the open questions with their recommendation, and the phases and contracts as they stand if every recommendation is accepted. A "yes" accepts all of it; save nothing before it.

Done when nothing that changes a contract or a phase is still open.

### 4. Propose decisions, phases and contracts

Propose the phases and contracts for approval in the project's format, after the concept. Show two cuts only when both are reasonable and change what must be reviewed. Give every delivery phase a `Review:` line, a conditional one included, set by what that phase itself touches: each phase that moves money is `independent, high risk`, not only the first. Use `independent, high risk` for money, personal data stored, exported or sent somewhere new, authentication or permissions, concurrency, a migration or deleting data. Name the risk to examine. Use `independent` for the first piece of its kind, a contract change or a new collaboration between modules or contexts, and `self` for a phase that copies a neighbor (name it).

Done when the user has accepted the contracts and the phases explicitly.

### 5. Save the plan

Only after approval, and as it was approved. Something you would add now (an assumption, a wave or a `Blocked by` the approved plan did not have, an out-of-scope line) is a change to the plan: propose it before saving, or save the approved version and list the suggestion after it. Where:

- Default: a file at `.agents/plans/<YYYY-MM-DD>-<slug>.md`, with the shape of `resources/plan-template.md`.
- If the team tracks work in issues: a parent issue for the plan and one child issue per phase. See `resources/plan-in-issues.md`.

Everything in the plan in the project's working language, one language for everything the agent reads.

### 6. Offer the next step

Record where the approved plan lives and which phase is ready to implement. Publishing the plan follows `forjar-workflow/resources/decisions.md`.

## Shape of the plan

```
Goal        1 to 3 sentences
Concept     4 to 6 lines including Model (glossary terms and invariants), validated first (large or open changes only)
Context     files to copy from and convention docs that apply, as links
Decisions   one line per decision or assumption not requested, with the discarded alternative.
            Then the risks that change a phase or a contract (abuse, privacy, money, data loss,
            concurrency), each with where it is handled: a phase, accepted, or out of scope.
            Last line: out of scope
Phases      vertical slices, each with contracts, tasks and "done when"
Next step   one sentence: which phase comes next
```

### Phases

- **One phase, one solid PR.** Each phase is a vertical slice that holds up by itself and lands as a single PR. Bad: the controller in phase 1 and the use case it calls in phase 2. Good: the whole happy path in phase 1 (interface, logic, persistence and tests). Split only for risk, a hard dependency or a point where the user must validate before the rest, never by file, layer, size or sibling operations of one flow. When one step leads to a later one (a request now, a reaction to an event later), each step is a phase the user can take and see working.
- **Early feedback.** Phase 1 produces something the user can see, use or run, even if rough. When nothing visible changes (a migration, a refactor, a provider swap), that something is a check the user can run that was absent or red before.
- **Always green.** After any phase, the main branch could take it as it is: build, checks and tests pass.
- **New tooling.** A new dependency gets its own phase only when it carries risk or unblocks parallel phases; otherwise it travels in the first phase that needs it.
- **Copy the neighbor.** Each task names the existing code to imitate: "copying `RestockAlertRequester`".
- **Few tests.** Prove each behavior with as few tests as possible, at the lowest level.
- **Done when.** Each phase ends with observable checks. When the phase changes behavior at a public entry point, name the check that exercises it there and the result it should produce. A command and its result, a screen and what it shows, or a request and its response can be sufficient. When the scope carries a `Signal` from its roadmap ticket, the phase that ships it emits it.
- **Fixed ending.** Each phase ends with these two tasks, in order. `forjar-implement` runs them as its own closing steps, so they are the last thing done in the phase:
  1. Run the project's full verification command (`CI` in the profile) and fix what fails beyond the recorded baseline.
  2. Evaluate the contracts, review and evidence with `forjar-evaluate` at the level stated in the phase. Record the outcome and the next step.

### Phases that do not fit the mold

- **A change to stored data, events or a public API**, by `Stage`: `prototype` and `pre-users` change it directly, move every caller and delete the old shape in the same phase, accepting downtime; no shims, no expand-migrate-contract. `live`: expand (the new shape beside the old, kept in step), migrate (an idempotent backfill in batches, consumers moved), contract (the old shape removed). Each phase ships alone and says how it is rolled back; only contract cannot be undone, and the plan says so.
- **An unknown that decides a contract**: a probe before the phases, not a numbered phase. One unknown, an explicit cap (a fixed number of calls, checks or attempts, never just "short"), code that is thrown away, and the answer and the contract it settles written under Decisions. No contracts, tests, `Review:` line or evaluation for it. The phases that depend on the answer are detailed once it is known, or in one line per possible answer.

### Public contracts

What the user approves instead of code. Per phase, list only the kinds that change, in the public interface of the project's pattern:

- public operations in the pattern's interface: functions or routes in `plain`/`feature-crud`, module public functions/types in `modular`, use case signatures and ports in `hexagonal` (inputs and outputs, not injected dependencies),
- endpoints (method, path, shapes, named error to status) and event consumers, subscribers or webhooks (trigger/event, how duplicate delivery is made safe),
- events by message name, with the attributes they add to entity/aggregate id, `eventId` and `occurredOn`,
- every test case, as a behavior sentence, grouped by suite. Every business rule in the user's request is one of them or is listed as out of scope (or untested, in `prototype`),
- schema changes,
- every text a user will read, because wording is a promise too.

If the user brings no contracts, propose them from the research. They are what the user reviews: the what before the how.

### Waves

When two phases do not depend on each other, say so, so they can be delegated in parallel:

- A phase lists `Blocked by: <phase>` only for hard dependencies. Try to remove each one first with a contract agreed up front.
- Phases that touch disjoint files and share only an agreed contract go in the same wave.
- Two phases that touch the same files are never in the same wave.
- Number the phases in the order they will be delivered. A wave is a note on each phase, never a reason to list phases out of order.
- Parallel phases name their seams: `Seams: <what is stitched between lanes and in which phase it closes>`.

## What is not done

- A final phase for tests, docs or cleanup.
- Flags outside `live`.
- Time estimates or points.
