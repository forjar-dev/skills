# Decisions and escalation

A fact the repo, the docs or a run can answer is found, never asked; a fact only a human holds is asked once. A decision has an owner.

## Who decides
Decide alone only a choice that is reversible, inside the approved scope, and outside these
owners: product intent, money (price, spend, billing), security and permissions, personal
data, anything public or sent to a third party, deleting data. A reversible hardening that only
reduces exposure or rejects clearly abusive input without changing an agreed contract (such as
redacting personal data from an error message or rejecting a malformed id) is a **Ruling**, not a gate.
It is allowed, not expected: add a limit, guard, retry or option nobody asked for only when leaving it out loses money, data or access; otherwise mention it in one line.
The `Decisions` line of the Project profile names the owners; without it, these areas are the human's.
A recommendation is not a decision.

## Two lanes
- **Ruling** (reversible, in scope, not owned): decide, keep going, record it in the plan's
  Decisions or the report: `Ruling: <what> — <why> — <cost if wrong> — <how to undo>`.
  If you cannot write the cost, it is a gate.
- **Gate** (anything else): ask once, one batch of at most five. Per item: the decision, your
  recommendation as a proposal a plain "yes" accepts, with its trade-off in one line (no menu; when no fact supports one, such as a price, say so and give only the safe default), and the safe
  default if nobody answers.

## How to ask depends on the run
The harness says which. If it does not, assume you cannot wait.
- Interactive: ask the batch and wait.
- Asynchronous (tracker item, issue, comment): post the batch once, where `Decisions` says
  (`ask in`), else where the task came from. Keep working on whatever the answer does not block.
- No channel (worker, CI): do not ask. Finish the unblocked part, stop at the gate, and put
  the batch in the report under `Blocked: decision needed`.

## How to explain
Start with what happened or what you need from them, in plain words. Leave out a term they have not
used, or define it the first time it appears. When they say they do not understand, never repeat the
text: say it another way, with one concrete example.

## Publishing
A push, a PR, an issue or a comment is public. Publish only what `Decisions` allows
(`may publish`), or what the harness grants. If neither says: interactive, ask once;
asynchronous or no channel, publish nothing and report what is ready to publish.
Posting a gate's batch where `How to ask` says is asking, not publishing.

## No answer
Silence is not approval. Do not take the recommendation and do not start the blocked work.
Do the safe default (the option that commits nothing unapproved; an unpriced option is not offered) only if it is reversible, labeled `pending approval`. Ask again once, in
the same place, only if a fact changed. Never report as approved what no human accepted.
`Waiting`: a gate asked and not yet answered; it stops only its branch, never the rest.
More than five Rulings in one scope means the plan was underspecified: go back to it.
