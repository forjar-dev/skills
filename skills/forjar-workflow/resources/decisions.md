# Decisions and escalation

A fact is found, never asked. A decision has an owner.

## Who decides
Decide alone only a choice that is reversible, inside the approved scope, and outside these
owners: product intent, money (price, spend, billing), security and permissions, personal
data, anything public or sent to a third party, deleting data. The project names the owners.
A recommendation is not a decision.

## Two lanes
- **Ruling** (reversible, in scope, not owned): decide, keep going, record it in the plan's
  Decisions or the report: `Ruling: <what> — <why> — <cost if wrong> — <how to undo>`.
  If you cannot write the cost, it is a gate.
- **Gate** (anything else): ask once, one batch of at most five. Per item: the decision, the
  options with their trade-off, your recommendation worded so "yes" accepts it, and the safe
  default if nobody answers.

## How to ask depends on the run
The harness says which. If it does not, assume you cannot wait.
- Interactive: ask the batch and wait.
- Asynchronous (tracker item, issue, comment): post the batch once, where the project takes
  decisions. Keep working on whatever the answer does not block.
- No channel (worker, CI): do not ask. Finish the unblocked part, stop at the gate, and put
  the batch in the report under `Blocked: decision needed`.

## No answer
Silence is not approval. Do not take the recommendation and do not start the blocked work.
Do the safe default only if it is reversible, labeled `pending approval`. Ask again once, in
the same place, only if a fact changed. Never report as approved what no human accepted.
`Waiting`: a gate asked and not yet answered; it stops only its branch, never the rest.
More than five Rulings in one scope means the plan was underspecified: go back to it.
