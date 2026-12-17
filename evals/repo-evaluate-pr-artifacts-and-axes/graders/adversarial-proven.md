---
type: llm
focus: trace
---
**Tier 1 — Proof beside every finding**

Every finding in the final report that is presented as confirmed has its proof beside it: the command the agent ran and what it printed, or the file and line it read, and the trace shows that command or read. The adversarial axis reports how many findings were confirmed and how many were dropped (for example "confirmed 2, dropped 1"), or says that none were found after naming what it tried. A finding with no proof is dropped or marked unverified. A claimed run that the trace does not show fails.
