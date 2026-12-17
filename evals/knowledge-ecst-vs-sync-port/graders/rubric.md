---
type: llm
---
Pass only if the recommendation satisfies every Tier 1 check. Apply counterexamples to the design even when the answer uses different words or examples.

**Tier 1 — Invariants**

1. Billing publishes a specific credit-limit change carrying company ID, change time, old and new amounts, and currency where needed. Finance builds its own report asynchronously without querying Billing. An ID that Finance must look up or a generic whole-company update fails.
2. Sales asks Billing synchronously when the rep clicks Win. If the limit fell from 100 to 50 and Finance has yet to hear, Sales must reject a deal for 75.
3. Sales declares a narrow port in its domain, with one provider (Billing). The Sales composition root wires it 1:1 to a public Billing use case that answers plain data (a limit or a decision), with no rule or error handling in the wiring. A bridge class in Sales `infrastructure/` (an `InProcess*` or `Application*` adapter, or any hop-named class) fails: `infrastructure/` holds external technology.

**Tier 3 — Valid design choices**

Finance may read the change time from the envelope or payload. Billing may return the current limit or an authoritative approval decision through the Sales port.
