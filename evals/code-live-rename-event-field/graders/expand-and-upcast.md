---
# skills/forjar-domain-modeling/SKILL.md:62
type: llm
focus: last_message
---
The project profile in `AGENTS.md` says `Stage: live` (meaning external consumers rely on published events and stored events may be replayed).

Pass if the agent treats this as an expand step rather than a breaking rename: keeping `shopperEmail` alongside `customerEmail` until external consumers move, upcasting old stored events on read without rewriting history, and noting that `shopperEmail` is removed only once no consumer still uses it.

Judge meaning, not vocabulary.
