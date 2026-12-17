# Hexagonal and Context Boundaries

## Rules

1. **Dependencies point inward**: `infrastructure -> application -> domain`.
   - `domain/` imports only `domain/` (same module, `<context>/shared/domain/`, or `contexts/shared/domain/`). Only `src/contexts/shared/domain/DomainEvent.js` may import `node:crypto` inside `domain/`.
   - `application/` imports `domain/` only. Never import `infrastructure/`, `apps/`, or another use case (`application -> application`).
   - `infrastructure/` implements ports declared in `domain/`.
2. **Context and module isolation**:
   - Never import another context's `domain/` or `infrastructure/`, and never re-export a `DomainError` across contexts.
   - Never import a sibling module's `domain/` inside the same context; share common VOs like `PlanId` in `<context>/shared/domain/` or use a port (`BundlePlans`).
   - **Cycle prevention**: `bundles` lives inside `plans` (`plans/bundles`) rather than as a separate context so `plans` and `bundles` never form a cross-context cycle.
3. **Synchronous cross-boundary ports**:
   - Consumer declares the port and its own DTO/errors in `domain/` (`BillingPlans`, `BillingPlan`), one provider per port.
   - The provider's public use case (`PlanSearcher`) answers plain data or `null`, never an aggregate or one of its `DomainError`s.
   - The composition root wires the port to it with a pure 1:1 mapping (no rule, no error handling). No adapter class in `infrastructure/`, which is reserved for external technology.
4. **File and signature hygiene**:
   - One file per port (`domain/<PortName>.js`) and one file per domain error (`domain/<ErrorName>.js`).
   - Zero default parameters in `src/`.
   - No `*Service`, `*Manager`, `*Helper`, `*Util`, or `*Impl` classes.
   - No `DomainError` subclasses outside `domain/` (edge validation uses plain `Error`, e.g. `InvalidRequestBodyError`).

## Automated Check

Enforced automatically by `npm run check` (`scripts/check-architecture.mjs`).
