# Nodes for a large effort

Use nodes when the fog is real: several sessions, teams or unknowns. Keep them in the discovery brief (`resources/brief.md`). A node settles one question; it is not a deliverable and it has no estimate.

| Type | Settled by | How | What comes out |
|---|---|---|---|
| `research` | A subagent with a fresh window | Reads and searches, cites sources | Facts with sources that feed a decision |
| `probe` | You | A throwaway prototype or query | One recorded answer; the probe is deleted |
| `decision` | Its owner | Asked with a recommendation (`forjar-workflow/resources/decisions.md`) | Decided, in the brief or an ADR |
| `task` | A person | Manual work that unblocks a decision (get access, run a survey) | The thing a decision needs |

Run independent `research` nodes in parallel. Take `decision` nodes a frontier at a time: the ones whose prerequisites are settled.

## Node or fog

A question is a **node** when you can state it precisely now: what is asked, who or what settles it, and what answer unblocks the next step. Otherwise it is **fog**: keep it in the brief's Fog list and revisit it when a node's answer sharpens it. The work is done when the fog is empty or deferred on purpose.

## Out of scope

A node is out of scope when answering it would not change the destination, a contract or a phase, or when its owner has said it is not now. Move it to Out of scope with the reason; do not leave it open.
