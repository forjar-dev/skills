---
name: forjar-discovery
description: "Load before roadmap or plan when a request is loose, the product or area is unfamiliar, or goals, terms or past decisions conflict: find the facts yourself, ask the human only decisions, and write down what is settled. Skip for closed tasks."
---

# Discovery

Discovery makes the destination, the facts and the decisions explicit before anyone plans. It produces shared understanding and written knowledge, never the change. Bets and scopes are `forjar-roadmap`. Planning one task is `forjar-plan`. A failure with an unknown cause is `forjar-diagnose`.

## Rule zero

The project's convention wins: where decisions, glossaries and product docs already live, and their language. Read the `# Project profile` of `AGENTS.md` (`forjar-workflow`). `Domain docs` lists what to read first and where to write. Without it, look for `GLOSSARY.md`, `docs/adr/` and `docs/`, and propose the line.

## When to skip

Skip it, in one line, when the task is closed: a fix with its test, a rename, or a change whose goal, words and shape the repo already settles. Skip it when a current plan or brief covers the task and nothing contradicts it. Run it when at least one holds:

- The request names a solution but not who needs it or why.
- You cannot explain how the area works today, or it has no docs.
- A term, goal or earlier decision conflicts with the code or the docs.
- The change touches another team's context or data.
- The work will not fit in one session.

## Steps

### 1. Read what exists

Read `Domain docs`, then the ADRs and product docs of the area (journeys, screens, specs), then the code and its tests. Stop when you can explain how the area works today. Never ask what a file answers.

Docs say what was intended; code says what happens. While you read, weigh evidence in this order: a decision a human approved, then a doc, then the tests, then the code. That order never settles a disagreement. When a doc or decision and the code disagree, record a **Conflict** in the findings you leave, citing both sides with `path:line` (the doc line and the code line, not a summary of them). A Conflict about what the product does, or in an owner's area (`forjar-workflow/resources/decisions.md`), is asked: recommend one side, worded as a proposal a plain "yes" accepts; until the owner answers it is Waiting and neither side is the rule. Never close one of these yourself, even when one side looks obviously right. A Conflict about structure or naming with no owner follows the area's ADR or the intentional convention of the code, as a **Ruling** that cites both lines.

### 2. Name the destination

In 3 to 5 lines: who, what changes for them, the approach (the recommended one while a decision is open), why now, what is out. This is the plan's Concept; do not write it twice. Done when someone outside the task can say what success looks like.

### 3. Sort every unknown

| Kind | Who settles it | How |
|---|---|---|
| Fact about the repo or the world | You | Read, search, run. Wide reads go to a subagent with a fresh window. Cite the source |
| Fact only a human holds (who uses it, what exists outside the repo) | The human | Ask once |
| Empirical doubt (will it work, how should it feel) | An experiment | A throwaway probe; record the answer |
| Decision (product, trade-off, wording, boundary) | Its owner | Ask, with a recommendation |

Mark each fact `verified` (with its source) or `inferred`. Before saying something does not exist, search for it by name.

### 4. Ask one round

The round is the frontier: every open decision whose prerequisites are settled. Ask only what changes the product, a boundary or a contract, spends outside the budget, or belongs to an owner. At most five, numbered, each in the form "Decision · recommendation as a proposal that a plain "yes" accepts (no menu, no negative question) · safe default if nobody answers, different from the recommendation unless it is reversible and applied as pending approval", with what it changes. Owners, lanes and run modes: `forjar-workflow/resources/decisions.md`.

- Interactive: ask, wait, recompute the frontier, repeat while answers open new questions.
- Asynchronous: one round, posted once where `Decisions` says (`ask in`), else where the task came from. No channel (a worker, CI): do not ask; leave the round in the report under `Blocked: decision needed`. In both, a reversible choice outside any owner's area proceeds as a **Ruling**; anything else is **Waiting** and stops only its branch. If nobody answers, the recommendation is not taken: only the safe default applies, if it is reversible, labeled `pending approval`.

Never answer for the human. A Ruling is not a decision, and silence is not approval.

### 5. Write as you go

- **Glossary**: when a term resolves, edit `GLOSSARY.md` at once with `forjar-domain-modeling`. Language only.
- **ADR**: only when the decision is hard to reverse, surprising without context and a real trade-off. All three. Format: `resources/adr-format.md`.
- **Product page**: when agents keep re-deriving who the users are or what was decided, create or extend `docs/product.md` (`resources/product-page.md`) and name it in `Domain docs`. Never a doc nobody will read.
- **Outcome**: if a plan follows, it goes straight into the plan's Concept, Context and Decisions. Write a brief (`.agents/discovery/<slug>.md`, or the tracker issue; `resources/brief.md`) only when an answer is awaited across sessions, the effort is large, or the next step is the roadmap.

A decision lives in one place. Link to it; never copy it.

### 6. Stop and hand off

Done when every question that changes a contract or a phase is Decided, a Ruling or Waiting, the fog is empty or deferred on purpose, and the human has confirmed the destination. Hand off to exactly one, and name the next skill, not the shape of the work:

- **`forjar-plan`**: the destination is clear and fits one scope.
- **`forjar-roadmap`**: the value is an unproven bet, or the work is more than one scope.
- **Do not build**: something that exists, a setting or a fake door covers it. Give the evidence in one line; the human closes it.
- **Wait**: a Waiting decision blocks the destination. Post it, stop, resume from the brief.

## Large efforts

When the fog is real (several sessions, teams or unknowns), keep one brief with a list of nodes. Each node settles one question, not a deliverable: `research` (fresh subagent, cited, feeds a decision), `probe` (throwaway, answer recorded), `decision` (the owner's), `task` (manual work that unblocks a decision). Run research in parallel; take decisions a frontier at a time. A question you can state precisely now is a node; one you cannot is fog. Done when the fog is empty. Details: `resources/nodes.md`.

## What is not done

- Writing code, tickets, the plan's phases, or naming the methods, endpoints or use cases of the coming scope. A probe is thrown away.
- Asking facts, one question at a time in async mode, or a second round to fill a template.
- Saying a human decided what they did not, or calling a doc true without a source.
- ADRs for easy choices, glossary entries for programming terms, a brief for a closed task.
- Time estimates.
- A question without a recommendation: if you cannot recommend, find the fact that would let you; if no fact can (a price, a name), say so and give the safe default.

## Checklist

- [ ] Did I read docs, ADRs and code before the first question?
- [ ] Does every fact carry a source or `inferred`?
- [ ] Does every question change a product, boundary or contract, with a recommendation and a safe default?
- [ ] Is every unconfirmed choice a Ruling or Waiting, never Decided?
- [ ] Is each settled term, decision and conflict where the next agent will read it?
- [ ] Did I hand off to exactly one next step?
