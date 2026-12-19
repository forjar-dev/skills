# Recurrence mode

Run when the same class of mistake happens a second time, or an incident was diagnosed. Not
on a schedule, not for a one-off. A single user correction is the default mode of `SKILL.md`.

## Triggers
- The same class of confirmed finding in two evaluations or reviews.
- The same check failing twice for the same reason.
- A diagnosed incident: one case is enough, it cost something. Take its first-look signal.
For the first two, find both cases in past PRs, reviews, plans and the project's memory before
acting. Only one found: no class yet, write nothing.

## Route each class to the highest layer that works
1. Remove the cause: one owner for the state; delete the old way an agent would copy.
2. A check, by the ladder in `SKILL.md`. For runtime failures, an alert counts.
3. A short doc with `Not checked:`, only for judgment.
4. One dated line in the project's memory, only if it will still hold and change what an
   agent does in six months and nothing above fits. Never a new file for lessons.
Drop what none of them fits.

## Output
Change the environment, not the product: the cause removed, the check or alert, the doc or the memory line. Old violations
follow step 4 of `SKILL.md` by `Stage`. One class per change. Prove the check fails on the real
earlier case. Report: the class, its cases, the layer chosen, why no higher layer.
