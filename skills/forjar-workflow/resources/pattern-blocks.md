# Pattern blocks

`forjar-workflow` copies only the single block matching `Architecture:` in `# Project profile` into a repository's `AGENTS.md`.

## plain

- Functions over classes (`src/main`, `src/<thing>`); pass I/O, clock and DB handles as arguments.
- Inline test literals; behavior tests over functions or commands; no layers, ports or builders unless earned.

## feature-crud

- One folder per feature: `src/features/<feature>/<feature>.{routes,service,schema,queries}`. One plain function per action taking `db`/`tx` first. Features never import another feature's `queries`.
- Constraints in the database + schema validation at the edge; first real invariant gets a named function (or climbs to `modular`).
- Feature tests against real HTTP and DB with small table builders; no repositories, ports or mothers.

## modular

- `src/modules/<module>/index` is the sole public surface; siblings never import internal files or each other's tables or errors.
- Synchronous cross-module calls use the provider's narrow public interface wired in the composition root, returning plain data or `null`; asynchronous calls use events with primitives (ECST).
- Module tests through `index` with real internals, small handwritten doubles for sibling modules and builders (Object Mothers once a module has real aggregates).

## hexagonal

- `context/module/{domain,application,infrastructure}`, plural module per aggregate, one folder per use case; dependencies point strictly inward (`infrastructure → application → domain`), never `application → application`, never cross-context `domain`/`infrastructure`.
- One agent-noun use case class per action (`UserCreator`, `ProductFinder`, `ProductsSearcher`), one action-named method, primitives in, primitives or DTO out; ports in `domain/`, technology-prefixed adapters in `infrastructure/`, 1:1 cross-context wiring in `compose.ts` (no bridge classes); subscribers `<Action>On<Event>` in `infrastructure/`.
- `AggregateRoot` with private constructor, `create()`, `fromPrimitives()`, `toPrimitives()`; one repository port per aggregate (`save`, `search`, `matching(criteria)`), `find` in a finder; `UnitOfWork` port for multi-aggregate transactions.
- Unit tests per use case and subscriber with real domain, Object Mothers and `Mock*` (or generic intent helper) over own ports; integration tests per adapter.
