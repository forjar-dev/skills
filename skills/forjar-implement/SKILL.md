---
name: forjar-implement
description: "Use when asked to implement, continue or resume an approved scope: a phase of a plan or a self-contained ticket. Keep its contracts, run the local loop, delegate with fresh windows, verify and capture evidence, or when it hits a choice the plan left open."
---

# Implement

A scope is the unit of work: a phase of an approved plan or a self-contained ticket with its checks. It has its own contracts and completion criteria and lands as one solid PR. A change to an approved contract needs a decision before the affected work proceeds.

## Rule zero

The plan, the ticket and the project's conventions win over this skill. When they say to copy a file, its shape wins over any default from the other skills. The project or harness decides how work is delegated; publishing follows `forjar-workflow/resources/decisions.md`. Without `may publish` in `Decisions` or a grant from the harness, an asynchronous or no-channel run publishes nothing and reports what is ready to publish.

## Steps

### 1. Find the scope

- **With a plan:** if the user did not name it, look in `.agents/plans/` or the tracker the plan uses. If more than one matches, pick none: list them with status and date, leave out `status: done`, and ask. The current scope is the first with an unchecked task; if Next step says otherwise, the checkboxes win: say so and correct Next step. When the plan has no checkboxes (an RFC, a design doc), check each "done when" against the code, report what you found and ask where to start. When the plan lives in issues, the rule is in `forjar-plan/resources/plan-in-issues.md`.
- **Without a plan:** a ticket or a request is enough. What the request only implies (contracts, checks) is derived from it and listed in the report. If the change needs a decision nobody made, or meets a condition of `forjar-plan`'s "When not to plan", say so and use `forjar-plan`.
- If the scope is blocked by one that is not done, say which, and offer one that is not blocked, or stop. If everything is done, say so and stop.

Done when you can name the scope, its contracts, its tasks and its "done when".

### 2. Load only what it needs

Read the scope, the files it says to copy and the convention docs listed in its context. Read `Stage`, `Verify`, `Run` and `CI` in the `# Project profile` of `AGENTS.md`. Check the working tree: if it holds unrelated changes, say so before touching anything.

Run the verification command before changing anything. Record any pre-existing failure. Resolve the baseline separately or get a decision to proceed with it recorded. Never fix, skip or silence it inside the scope.

### 3. Implement

- With a plan, set its `status` to `in-progress` if it was `approved`, and check each task as it is done.
- Minimal, focused changes. Copy the pattern of the neighboring feature. Keep the contracts exactly as approved: names, signatures, event attributes, test case names, copy.
- Keep refactors and behavior changes separately reviewable. Update the docs the scope affects in the same change.
- Delegate only independent work on disjoint files, with a subagent that starts with a **fresh window**: it gets the brief of `resources/worker-brief.md` and nothing of this conversation. Its internal tasks converge on the same branch and the same PR. Its report is a claim to verify.

**Raise a decision** when a task is unclear, a contract cannot hold as written, the work needs something beyond the plan or ticket, a check fails and the only way to pass it is editing the check or its exemption list, or the scope turns out larger than one review: stop at the first green point that stands alone and propose the split. Decide alone only what is reversible, in scope and outside every owner (product intent, money, security and permissions, personal data, anything public or sent to a third party, deleting data), and record it as a Ruling; easy to change is not the test. Anything else is a gate, asked once as `forjar-workflow/resources/decisions.md` says: a recommendation worded so "yes" accepts it (none for a price or a name no fact supports) and the safe default, the option that commits nothing unapproved (an unpriced option is not offered), applied only if reversible and labeled `pending approval`. With no channel, put it in the report under `Blocked: decision needed`.

If an approved contract cannot hold with the interfaces that exist, leave the contract and its producer unchanged. Describe the incompatibility, the alternatives and your recommendation, and record the approved decision in the plan's Decisions, or as an ADR when it passes the three tests of `forjar-discovery/resources/adr-format.md` before implementing it.

### 4. Local loop in three levels

Iterate cheap to expensive, never skipping to the last:

1. **File:** the test or check of the file just touched, after each edit.
2. **Affected:** the tests and checks of everything that depends on what changed (the module, its callers).
3. **Final suite:** the `CI` command of the profile (types, lint, tests), once the scope is complete.

Fix what fails at the level where it appears. "Done" requires level 3 green, the scope's "done when" checks and, when behavior changed and there is an entry point, a check in the running application, started with `Run` when the profile has it, with the seed data. Without an entry point, say that nothing can be run yet.

### 5. Capture raw material

While the scope still runs, keep what `forjar-evaluate` needs for the PR and its artifacts: the exact commands and their real output, the failure as it was before a fix, the same input run on both sides, screenshots or outputs taken in a temporary directory outside the repository, and what you could not run. Raw, not written up: `forjar-evaluate` turns it into evidence.

### 6. Evaluate

Evaluate against the approved contracts using `forjar-evaluate`. A green run covers verification; evaluation also covers scope, the required review and evidence. Fix confirmed findings inside the scope and list the rest.

This step is not optional because the scope was small, tests passed or you already know of a problem. If the skill cannot be loaded, do not improvise: say so, leave the evaluation unchecked and close as "not evaluated". Leave it unchecked while a required review is outstanding.

### 7. Record the outcome and next step

- Report what changed, the verification command and its real result, each contract checked against the code, the evaluation, and what you could not check.
- With a plan, update checked tasks, `updated`, `implemented_by` if the project records provenance, **Next step**, and `status: done` after the last scope. It ends in one of two states, never in between: **evaluated** (every task checked, Next step names the following scope with non-blocking open points) or **not evaluated** (evaluate, and verify if not green, left unchecked; Next step says "finish verification/evaluation" so the next run resumes this scope). Without a plan, the report is the record.
- If the user corrected a convention, list it for `forjar-rule`. If the same class of finding has now appeared twice, or an incident was diagnosed, list it for `forjar-rule` (Recurrence). Otherwise say nothing about rules.

## What is not done

- Expanding the agreed scope or bypassing the project's delivery protections.
- Changing a contract, a test name or the copy silently.
- Editing a check, its configuration or its exemption list so the change passes.
- Reporting a check as passed that was not run.
- Handing a subagent this conversation instead of a brief.

## Checklist

- [ ] Is this the current scope, and are its dependencies done?
- [ ] Did I load only the scope, its files to copy and its docs?
- [ ] If I delegated, did a fresh-window brief carry the contracts verbatim and the files owned?
- [ ] Are the contracts exactly as approved?
- [ ] Did the loop reach the final suite green, and did I check the "done when"?
- [ ] Did I keep the raw material and evaluate at the required review level?
- [ ] Does the plan, or my report, show what is complete and what comes next?
