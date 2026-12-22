---
name: forjar-evaluate
description: "Evaluate a finished change, yours or one you were asked to review, before it is committed or merged, a rename or docs fix included: contracts, architecture and standards, adversarial testing, evidence, and a PR readable in 60 seconds. Writing new tests belongs to forjar-testing."
---

# Evaluate

Judge a change on the evidence that it meets its contracts, and prepare it so a human decides in one sitting. Report what was checked and what was not.

## Rule zero

The project's checks, PR template and review rules win. If the repository has a PR template, fill that one. If it defines review levels, use them. `Stage` and `PR Artifacts` come from the `# Project profile` of `AGENTS.md` (`forjar-workflow`).

## Mechanical changes

A change with no behavior (docs, configuration, a rename) takes a short path: run the checks, confirm nothing still uses the old name, and give a short report (no PR template, no three-axis review, no independent reviewer) with four lines: the verdict, the check result, confirmation the old name is gone, and what you could not verify (any unrun check, unavailable tool, or diff taken on trust without version control). The verdict is "Ready." unless something in the change is wrong, or "Ready, with open points" when a check could not run or is red only in the recorded baseline. A problem in code the change did not touch is one line at the end.

## Review only

When you were asked only to review a change you did not write (a PR, a branch, a diff), and not to prepare it for commit or write its PR, you are the independent review. Do steps 1 to 3 with the questions of `resources/review-brief.md`, then report with the verdict of step 6 on the first line, and stop: do not delegate it, fix it, write its PR or publish. Without a plan, rebuild the contracts from the PR and its ticket and mark them `unapproved`. A finding in an owner's area (`forjar-workflow/resources/decisions.md`) is never "Ready."; a confirmed defect is "Not ready" whoever owns the fix.

## Steps

### 1. Gather what the change promised

- The scope's contracts and "done when" (a plan phase or a ticket). Without either, the task as the user stated it.
- The diff of this change only: the working tree against `HEAD` while uncommitted (new files included), or against the commit where it started once committed on its own branch. Never against an older base that mixes in earlier work. If a comparison is unavailable, review the supplied diff and leave Git metadata alone.
- The verification command: `CI` in the `# Project profile`, else the project configuration. `Verify` alone does not verify a finished change.

Done when you can state what the change was supposed to do, in one sentence, and against which base.

### 2. Run the checks

Run the verification command and record the exact command and its real result. Fix what fails beyond the recorded baseline (`forjar-implement` step 2) and run again, or stop and report. Only a green check counts as verified. For a missing prerequisite, try the relevant read-only check once when permitted; record the command, its diagnostic and the coverage lost. A prohibited command is unrun: quote the restriction. An environment limitation is an open point.

### 3. Review on three separate axes

Each axis gets its own result and its own verdict. Never blend them in one score.

**A. Contracts / Spec.** For each approved contract, confirm in the diff that it exists as agreed: names, signatures, event attributes, test suites and case names, schema, copy. Compare by meaning under the repository's conventions; name the difference without calling it a mismatch. Then the other way: a public contract the plan did not list is scope creep; a listed test missing, renamed or weakened is a finding; behavior the contracts defer is at most an open point; a check, its configuration or its exemptions changed without being asked is a finding. Approved mockups and copy are contracts too. A Ruling in an owned area (`forjar-workflow/resources/decisions.md`) is a finding. A scope with a `Signal` emits it: show where.

**B. Architecture / Standards.** The knowledge skills that apply for the profile's `Architecture` (`forjar-architecture`, `forjar-domain-modeling`, `forjar-data-and-integration`, `forjar-testing`, `forjar-clean-code`, `forjar-frontend`, plus `forjar-hexagonal-architecture` only when `hexagonal`). Look for Fowler's smells in the diff: Shotgun Surgery, Feature Envy, Data Clumps, Primitive Obsession, Speculative Generality, Middle Man, Divergent Change, Long Parameter List. Each finding cites the line of the doc it breaks. Outside `live`, compatibility shims and flags are findings. A change that contradicts an ADR or the product page of the area is a finding; cite its line.

**C. Adversarial, proven.** Try to break it: inputs, states, concurrency, redelivery of an event (an id derived from the event and an atomic check-and-insert before any external effect), partial failure. A finding counts only with its proof beside it: the command you ran and its output, or the file and line you read. Without proof, drop it or list it as unverified. Report **"confirmed N, dropped M"** with the reason for each drop. A finding that argues against a decision recorded in the plan is "challenges decision <X>": the user decides.

### 4. Get an independent review

The author's reading is anchored on its own intent. Get a second that is not. **Level:** the plan's `Review:` line, or decide by what the change touches, never by its size:

- **independent, high risk**: money, personal data stored, exported or sent somewhere new (a new table or column holding it, an export, a send to a third party; not reading it or passing it on as before), authentication or permissions, concurrency, a migration, or deleting data. Needs expertise in that risk and evidence of its failure modes.
- **independent**: the first piece of its kind, a public contract changed beyond the plan, or a new collaboration between modules or contexts.
- **self**: none of the above applies, and it copies an existing neighbor inside the approved or derived contracts (identify the precedent), is a small fix with its test, or is mechanical.

An independent reviewer did not author the change and has none of its working context; give it the diff, the contracts and the convention paths, never your reasoning or conclusion (`resources/review-brief.md`). Launch it only after axis A finds every contract met, before the verdict, and verify each finding as in axis C. With a contract broken, do not launch it: the verdict is Not ready, and the review runs on the fixed version. At level self, make a separate pass yourself reading only the diff and contracts. A "self" copy that does not follow its neighbor goes up to independent. Only when this environment has no subagent tool, say so in one line and write `Review pending: <level>, by a person` first in Next step (in the report when there is no plan): nothing merges before it, and the verdict is at most Ready, with open points.

Done when every confirmed finding is fixed or listed for the user.

### 5. Capture evidence

First write the one sentence the evidence must support. Choose by the kind of change (details in `resources/evidence.md`):

| Change | Evidence |
|---|---|
| Visual | Before and after screenshots, same state and viewport |
| Multi-step flow | A short recording, or the numbered sequence of states |
| Behavior without a visual | The same input on both sides and each output, trimmed |
| Architecture | Before and after diagrams of the affected part, same node names |
| Nothing observable (refactor, config, docs) | None: let the checks speak |

A fix needs its failure on record. Both sides use the same input and setup. Captures stay out of the repository. Reuse the raw material `forjar-implement` kept.

Done when someone who did not run the code can see the change, or you said why there is nothing to see.

### 6. Write the PR and publish artifacts

- Use the repository's template or `resources/pr-template.md`: Problem, Summary, **Merge Danger** (Door: two-way or one-way, and why; Blast radius; Undo; Did not check; Manual steps only if any), Artifacts & Verification. A reader decides in under 60 seconds; logs and long evidence go to artifacts.
- Publish `research`, `evidence` and `review` artifacts only when they help the reviewer, following `resources/pr-artifacts.md`. Outside GitHub or without the extension, put the compact evidence in the PR body and say in Did not check that no artifact was published.
- **Verdict**, first line of the report: **Not ready** (a red check outside the recorded baseline, a contract missing or changed, a confirmed finding that breaks promised behavior, loses data or opens a security hole), **Ready, with open points** (everything holds; some point or check is open; findings about unspecified behavior are decisions with your recommendation; a red baseline allows at most this), or **Ready.**
- When not ready, still write the text, marked as a draft with blocking findings on top. Every sentence is true today: never write what will be true after the fixes.

### 7. Report the result

Present the checks, the three axes, confirmed findings, evidence and requested text; omit empty sections. Publishing follows `forjar-workflow/resources/decisions.md` (a PR and its artifacts are public). With a plan, its status and next step reflect the verdict; offer to check unchecked tasks. If the user corrected a convention, list it for `forjar-rule`. If the same class of finding has now appeared twice, or an incident was diagnosed, list it for `forjar-rule` (Recurrence). Otherwise say nothing about rules.

## What is not done

- Editing a check or a test so the change passes.
- A PR description that repeats the commit list or pastes logs.
