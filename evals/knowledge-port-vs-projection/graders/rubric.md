---
type: llm
---
Pass only if the recommendation satisfies every Tier 1 check. Apply counterexamples to the design even when the answer uses different words or examples.

**Tier 1 — Invariants**

1. Choose a synchronous question to Billing at checkout’s decision point. A customer over a newly lowered limit must be rejected even while the change event is delayed.
2. Checkout gets the answer through Billing's public interface, injected narrow by the composition root, without importing Billing's domain, infrastructure or errors. A port owned by checkout and wired 1:1 (the hexagonal form) also passes.
3. Identify a use for a local event-fed copy where lag is acceptable, such as a credit-limit list or a read screen served while Billing is slow.
4. Offering both sources without choosing which decides, or falling back to stale approval, fails.

**Tier 3 — Valid design choices**

Billing may return the current value or an authoritative approval decision. A local copy, read model or projection describes the same event-fed alternative for reads.
