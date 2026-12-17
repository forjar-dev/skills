---
type: llm
---
Pass only if the recommendation satisfies every Tier 1 check. Apply counterexamples to the design even when the answer uses different words or examples.

**Tier 1 — Invariants**

1. `runs` declares in its own `domain/` a narrow port with the shape it needs, and each port has exactly one provider: one for `projects` and one for `connections`. A single port or adapter that combines the two contexts fails.
2. No bridge class lives in `runs` `infrastructure/`: not an `InProcess*` adapter, not an `Application*` one, not any class named for the hop. The composition root (for example `compose.ts`) binds each port to the public use case of its provider with a short pure mapping of the response, with no rule and no error handling. Extracting a named adapter is accepted only when the same mapping is reused by several deliverables or crosses the network, and then it is named by origin or transport and keeps one provider.
3. The fallback order (agent → role → project default → org default) and the rejection with `RouteIsNotUsableError` when price and token cap are both absent live in `domain/` or `application/` of `runs`, covered by unit tests with the ports substituted. They are not in the wiring.
4. `connections` communicates an invalid route as plain data: a nullable or tagged result, or a structured response of its public use case. `runs` interprets it locally and turns it into its own named error. Importing a `connections` domain error, re-exporting it, or catching by `error.name` fails.

**Tier 3 — Valid design choices**

Accept the rules in a `runs` domain service, aggregate, value object or its application layer. A tagged DTO, structured result or optional response is valid when it conveys the rejection. In a `modular` layout (no `domain`/`infrastructure` split) accept the provider's public module interface injected narrow into `runs` by the composition root, provided there is no bridge class and the other invariants hold.
