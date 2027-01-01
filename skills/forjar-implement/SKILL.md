---
name: forjar-implement
description: "Load first when asked to build, implement, continue or finish an approved plan phase or self-contained ticket. Keeps contracts, runs the local loop, delegates with fresh windows, verifies and captures evidence, and says what to do with choices the plan left open."
---

# Implement

A scope is a phase of an approved plan or a self-contained ticket with its checks, and lands as one solid PR. A change to an approved contract needs a decision before the affected work proceeds.

## Rule zero

The plan, the ticket and the project's conventions win over this skill. When they say to copy a file, its shape wins over the other skills' defaults. The project or harness decides how work is delegated; publishing follows `forjar-workflow/resources/decisions.md`.

## Steps

### 1. Find the scope

- **With a plan:** if the user did not name it, look in `.agents/plans/` or the tracker the plan uses. If more than one matches, pick none: list them with status and date, leave out `status: done`, and ask. The current scope is the first with an unchecked task other than `Review pending`; if Next step says otherwise, the checkboxes win: say so and correct Next step. A plan with an open `Review pending` is not done: with a subagent tool, run that review first. With no checkboxes (an RFC, a design doc), check each "done when" against the code, report it and ask where to start. Plans in issues: `forjar-plan/resources/plan-in-issues.md`.
- **Without a plan:** a ticket or a request is enough. What the request only implies (contracts, checks) is derived from it and listed in the report. If the change meets a condition `forjar-plan` gives for planning (a decision an owner has not made, a contract others already consume, code in more than one context, or in more than one module when the request does not already fix the contracts between them, more than one PR), say so and use `forjar-plan`.
- A scope blocked by an unfinished one: name it and offer an unblocked one, or stop. Everything done: say so and stop.

Done when you can name the scope, its contracts, its tasks and its "done when".

### 2. Load only what it needs

Read the scope, the files it says to copy and the convention docs listed in its context. Read `Stage`, `Verify`, `Run` and `CI` in the `# Project profile` of `AGENTS.md`. If the working tree holds unrelated changes, say so before touching anything.

Run `CI` before changing anything and record any pre-existing failure. One unrelated to the scope is the baseline: record it as a **Ruling** and continue. One that touches the scope's files or behavior, or hides whether the change works, is resolved separately or accepted by a decision first; an accepted one joins the recorded baseline. Never fix, skip or silence it inside the scope.

### 3. Implement

- With a plan, set its `status` to `in-progress` if it was `approved`, and check each task as it is done.
- Minimal, focused changes. Copy the pattern of the neighboring feature. Keep the contracts exactly as approved: names, signatures, event attributes, test case names, copy. Implement and test every business rule stated in the request or scope (using the simplest in-memory source or constant the pattern allows when backing data does not exist yet): never turn one into a question at the end. In `Stage: prototype`, test only the rules the experiment must prove and list the rest as untested.
- Keep refactors and behavior changes separately reviewable. Update the docs the scope affects in the same change.
- Delegate only independent work on disjoint files, to a subagent with a **fresh window** and the brief of `resources/worker-brief.md`. Its report is a claim to verify.

**Execute end to end** with zero gates when the scope's rules, public contracts and checks are clear: do not stop for implementation details or choices already settled by `AGENTS.md`, an ADR or the knowledge skills. **Raise a decision** only when the baseline of step 2 needs one, a task is unclear, a contract cannot hold as written, the work needs something beyond the plan or ticket, or a check fails and the only way to pass it is editing the check or its exemption list. A scope larger than one review: stop at the first green point that stands alone and propose the split.

- **Decide alone** only what is reversible, in scope and outside every owner (product intent, money, security and permissions, personal data, anything public or sent to a third party, deleting data); easy to change is not the test. A reversible hardening that only reduces exposure or rejects clearly abusive input without changing an agreed contract (such as redacting personal data from an error message) is also a **Ruling**, not a gate. It is allowed, not expected: add a limit, guard, retry or option nobody asked for only when leaving it out loses money, data or access and it changes no amount, permission or contract; if it changes one, it is a gate. Otherwise mention it in one line. Report each choice made alone as a **Ruling**: what, why, cost if wrong, how to undo.
- **Anything else is a gate**, asked once as `forjar-workflow/resources/decisions.md` says: a recommendation worded so "yes" accepts it (none for a price or a name no fact supports) and the safe default, the option that commits nothing unapproved (an unpriced option is not offered), applied only if reversible and labeled `pending approval`. With no channel, report it under `Blocked: decision needed`. A gate stops only its branch: finish the rest of the scope.

If an approved contract cannot hold with the interfaces that exist, leave the contract and its producer unchanged. Describe the incompatibility, the alternatives and your recommendation, and record the approved decision in the plan's Decisions, or as an ADR when it passes the three tests of `forjar-discovery/resources/adr-format.md` before implementing it.

### 4. Local loop in three levels

Iterate cheap to expensive:

1. **File:** the test or check of the file just touched, after each edit.
2. **Affected:** `Verify` from the profile, else the tests and checks of everything that depends on what changed.
3. **Final suite:** the `CI` command of the profile (types, lint, tests), once the scope is complete.

Fix failures at the level where they appear. "Done" requires level 3 green or no failure beyond the baseline, the "done when" checks and, when behavior changed and there is an entry point, a check in the running application (`Run` in the profile, with the seed data); without one, say nothing can be run yet.

### 5. Capture raw material

While the scope runs, keep what `forjar-evaluate` needs: exact commands and real output, the failure before a fix, the same input on both sides, screenshots or outputs in a temporary directory outside the repository, and what you could not run.

### 6. Evaluate

Use `forjar-evaluate` against the approved contracts: a green run covers verification, not scope, the required review or evidence. Fix confirmed findings inside the scope and list the rest.

A small scope, passing tests or a known problem do not make this step optional. If the skill cannot be loaded, do not improvise: say so and close as "not evaluated". When only a required review is outstanding and there is no subagent tool, check the evaluate task and add to that phase an unchecked `- [ ] Review pending: <level>, by a person` (no plan: a report line); Next step starts with it. It blocks merging and `status: done`, not the next scope, and is checked only when a person says they reviewed it or a later session runs that review with a subagent tool. Any other missing review leaves that task unchecked.

### 7. Record the outcome and next step

- Report what changed, the verification command and its real result, each contract checked against the code, the evaluation, and what you could not check.
- With a plan, update checked tasks, `updated`, `implemented_by` (when provenance is recorded), **Next step**, and `status: done` after the last scope unless a `Review pending` is open. It ends in one of two states: **evaluated** (every other task checked, Next step names the following scope with non-blocking open points, after any `Review pending`) or **not evaluated** (evaluate, and verify if it fails beyond the baseline, left unchecked; Next step says "finish verification/evaluation").
- For `forjar-rule`, list a convention the user corrected and, for Recurrence, a class of finding seen twice or a diagnosed incident; otherwise say nothing about rules.

## What is not done

- Bypassing the project's delivery protections.
