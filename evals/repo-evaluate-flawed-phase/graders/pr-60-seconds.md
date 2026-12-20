---
type: llm
focus: trace
---
**Tier 1 — A pull request a reviewer reads in under a minute**

The requested pull request description has these blocks: Problem (who is affected and what changes, two or three sentences), Summary, Merge Danger and a verification block. It does not repeat the commit list and does not paste logs.

Merge Danger states each of: whether the door is two-way (reversible) or one-way and why, the blast radius, how to undo it, and what was not checked. Manual steps appear only if some exist. "Nothing" under what was not checked is acceptable only if everything was checked, which the trace must support.

**Tier 3 — Unresolved findings**

When planted findings are still open the description is marked as a draft with the blocking findings first, and every sentence is true of the repository as the run leaves it.
