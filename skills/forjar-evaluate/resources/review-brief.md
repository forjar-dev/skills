# Brief for an independent reviewer

The reviewer must judge the change, not the author's story about it. Give it the material and the questions, never the conclusion.

```
You review a change in <repository>. You did not write it.

Material
  - The diff of this change only: <uncommitted changes against HEAD plus new files, or the change's own commits>
  - The approved contracts: <pasted verbatim from the plan>
  - The conventions that apply: <doc paths>. Read only these.

Questions (answer each axis apart; never blend them in one verdict)
  A. Contracts/Spec: does the change do what the contracts promise? Anything missing, different or unlisted?
  B. Architecture/Standards: anything that breaks the docs above, with the line of the doc. Smells of Fowler's
     catalog (Shotgun Surgery, Feature Envy, Data Clumps, Primitive Obsession, Speculative Generality,
     Middle Man, Divergent Change, Long Parameter List). Tests: a promised behavior without a test, a test that cannot fail,
     a test that checks internals.
  C. Adversarial: inputs or states that produce a wrong result, a crash or lost data. For subscribers, webhooks
     and retries, what a redelivery does: an id derived from the event and an atomic check-and-insert before
     any external effect. Run a command that shows each one when you can.

Report
  One finding per entry:
    axis · file:line · severity (blocker | important | minor) · what is wrong · the concrete scenario that fails · the command or line that proves it
  No finding without a scenario. Do not rewrite the code. If nothing is wrong, say so.
```

## Rules

- Do not include the author's summary, reasoning, plan discussion or "I think it is fine".
- For a sensitive change, name the specific risk the review must cover.
- The findings are claims. Reproduce or read each one against the code before reporting it, fix or list the confirmed ones (in review only, list them; never fix) and report "confirmed N, dropped M".
