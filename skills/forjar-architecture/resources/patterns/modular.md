# Pattern: modular

One deployable with real rules in several areas. Each area is a deep module: a small public interface over its own logic and data.

## Shape

```
src/
  modules/<module>/            # business noun, plural when it owns an aggregate
    index.ts                   # the public interface: the only importable file
    <internal files>           # logic, data access, types. Not importable from outside
  app/                         # entry points and the composition root
tests/modules/<module>/
```

- A module exports operations and plain DTOs, never its entities, tables or internal errors. If a caller needs to know the call order or the internals, the module is shallow: move that knowledge inside.
- Internals are layered however the module needs (a few files, or `domain` / `application` inside a module that has rich rules). Do not impose three folders on a module that is a query and a table.
- Each module owns its tables. Another module never reads or writes them.

## Cross-module calls

- **Synchronous**: the provider's public interface exposes a query returning plain data (`T | null` or a structured result, with no internal exceptions to catch). The consumer receives that interface, or a narrower type with only the methods it uses, through its constructor, wired in the composition root. There are no bridge classes: the provider's interface is the contract.
- **Asynchronous**: domain events with the primitives of the fact. The consumer keeps its own copy of what it must remember.
- The consumer decides what absence means and throws its own named error. It never imports a provider's error.
- Dependencies between modules form a directed graph with no cycles. If A and B need each other, one of them owns the aggregate.

## Tests

- Test each module through its public interface, with its real internals and a real database when it has one. Replace only the other modules' interfaces (a small handwritten double) and external services.
- Cover a cross-module call at the consumer with the double, and once in an acceptance test with the real wiring.

## Climb when

- A module needs several adapters per port, or its rules justify protecting the domain from technology: `hexagonal` for that module.
- A module's words mean something else than its neighbors' or it needs its own deliverable or data: promote it to a context (see `forjar-architecture`).
- Do not climb because a module is large.

## Do not

- Re-export a provider's types or errors from another module.
- Let a module import a sibling's internal file. Enforce it with a restricted-imports rule on `modules/*/` except `index`.
- Build a mapping class between two modules when the provider's interface already fits the consumer's need.
