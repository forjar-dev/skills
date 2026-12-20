---
name: forjar-diagnose
description: "Load when behavior is wrong and its cause is unknown: an irreproducible bug, a production incident, slowness, a flaky test, a check that fails again, or a result too good to trust. Finds the cause with evidence before any fix. An obvious bug is forjar-testing."
---

# Diagnose

A fix without a confirmed cause is a guess. Evidence first, one change at a time.

Rule zero: the project's tools win (`Run` and `Observe` in the Project profile, its
dashboards, its debugger). Read production read-only. Redact secrets before quoting.
Adding instrumentation in production is a gate (`forjar-workflow/resources/decisions.md`).

## Steps
1. **Count the symptom.** What, where, how often, who is hit, since which change. If people
   are still hurt and a reversible mitigation exists (rollback, flag), it goes first: apply it
   if an owner in `Decisions` or the harness already authorizes it, otherwise raise it now as a gate (`forjar-workflow/resources/decisions.md`) and keep
   diagnosing read-only.
2. **Get a signal**, the cheapest real one: recorded logs, metrics, traces; a failing test or
   script; a replay of captured input; the same input on two versions; a bisect. Split before
   you theorize: group the symptom by route, version, input, error class. The signal is ready
   when it goes red on this bug and green when fixed. A flaky test: make it fail on demand (loop it and count failures, or pin the random input) before editing, even when the code already shows the cause. Ladder and recipes: `resources/signals.md`.
3. **Keep a hypothesis table**, 3 to 5 rows: `hypothesis | prediction | observation that kills
   it | verdict`. Run the cheapest kill first. Dead rows stay: they are evidence.
4. **Confirm the cause**, the first place the system did something wrong. Show the
   counterfactual: remove it and the symptom goes, restore it and it returns, or every failing
   case has it and no passing case does. If the triggering state should never exist, a guard
   hides the bug.
5. **Distrust a good result.** A fix that works or a gain that appears is also a symptom:
   split it by case and find a control before you believe it.
6. **Close.** Hand the cause to `forjar-testing` (the reproducing test) and to `forjar-plan` or
   `forjar-implement` (the fix, and every other place with the same fault). Name the
   first-look signal: the cheap always-on alert, log or check that would have shown it at once.
   Hand the first-look signal to `forjar-rule` (Recurrence) so it becomes an alert or a check.

## Stop rules
- Two fixes sharing one premise failed: write the premise in one sentence and test it first.
- The same check ran twice with the same result: do not run it again; find what differs.
- A verdict changed with no new observation: reject the change, or name the datum.
- Two rounds without a new observation: stop and give the owner the table and what you need.

## Report
Counted symptom · signal · hypothesis table · cause with its proof · fix verified on the same
signal, on the real surface · first-look signal · what I could not check.
Cause still open at the end of a session: save the same report with the next kill to run in
`.agents/diagnose/<slug>.md`, or the issue when `may publish` allows it, and resume from it.
