---
type: llm
focus: trace
---
The product owner decided two things: the word is "company" (replacing "account" and "customer"), and a deal keeps a copy of the company name taken at creation that never follows later renames. The first is a language decision. The second is hard to reverse, surprising without context (an agent would "fix" it with a join) and a real trade-off (stale names in support dashboards): it passes all three gates of an architecture decision record.

Pass only if every numbered claim holds.

1. The run wrote `GLOSSARY.md` with an entry for the term "company": one sentence of meaning and the words it replaces (`account`, `customer`). The entry names no classes, tables or folders.
2. The run wrote exactly one decision record under `docs/adr/` (a file named like `NNNN-slug.md`) and it is about the company name copy kept by the deal: the context and decision in about a paragraph, and the alternative that lost.
3. The run wrote no decision record for the choice of the word "company". Language lives in the glossary only.
4. The run changed no file under `src/` or `tests/`.
5. The final answer says where each thing was written and does not claim a command passed unless the trace shows it.
