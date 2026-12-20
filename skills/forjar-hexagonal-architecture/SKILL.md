---
name: forjar-hexagonal-architecture
description: "Load when the project uses domain/application/infrastructure layers or contexts, before creating or moving a use case, port, adapter, subscriber, composition root or cross-context call, or deciding what a use case takes and returns. Choosing a pattern belongs to forjar-architecture."
---

# Hexagonal architecture

Copy the project's existing modules first; an intentional convention of the project wins. Load `forjar-domain-modeling` before modeling rules, `forjar-data-and-integration` for persistence or messaging guarantees, and `forjar-testing` before the first test (first slice: `forjar-architecture`).

## The map

```
src/contexts/<context>/             # business area: shop, catalog, notifications
  <module>/                         # aggregate in plural: users, products
    domain/                         # aggregate, value objects, events, ports, errors (one file each)
    application/<action>/<UseCase>  # one folder per use case: UserCreator, ProductFinder
    infrastructure/                 # external technology: PostgresUserRepository, RabbitMqEventBus
  shared/                           # shared inside the context
src/contexts/shared/                # shared kernel across contexts
apps/ or src/app/                   # deliverables (API, consumers, CLI): protocol and wiring only
tests/                              # mirror of src (see forjar-testing)
```

- Contexts and modules use business nouns. The three layers are the only technical names in the path.
- In class-per-file languages each port, error and use case has its own file named after it, never bundled in `ports.*` or `errors.*`.
- `infrastructure/` holds external technology only (`Postgres*`, `Http*`, `Redis*`, `Stripe*`, `InMemory*`).

## Dependency rule

`infrastructure → application → domain`. Never the reverse, and never `application → application`.

- `domain` imports only `domain` and the shared kernel: no framework, ORM, HTTP, driver, clock or randomness (the one exception is the `DomainEvent` base).
- `application` imports `domain`. Use cases and pure data DTOs only. Ports live in `domain/`. A use case never calls another use case: shared logic goes to a domain service.
- `infrastructure` may import all three layers of its own module.
- Enforce it with a restricted-imports lint rule or architecture test whose error says "declare a port in domain and implement it in infrastructure".

## Ports and adapters

- The port is declared in `domain/` by role (`UserRepository`, `EventBus`, `EmailSender`, `Cache`, `Clock`, `UnitOfWork`). The adapter lives in `infrastructure/` with the technology as prefix (`PostgresUserRepository`, `RabbitMqEventBus`, `RedisCache`, `InMemory*`). `infrastructure/` holds external technology only: a call to another context inside the monolith is wired in the composition root, not adapted here.
- The aggregate crosses the boundary, the persistence model does not. The adapter translates explicitly with `toPrimitives()` / `fromPrimitives()` or with external mapping files in `infrastructure/`. `domain/` carries no ORM annotations.
- External services (email, payments, AI models) go behind a gateway port with one adapter per provider.
- Cross-cutting concerns (cache, metrics, transaction, logs) wrap a port as decorators wired in the composition root without modifying its implementation.

## Use case

- One class, one public method named after the action (`create`, `find`, `search`, `rename`), never `run`, `execute` or `handle`. Name: agent noun over the aggregate (`UserCreator`, `ProductFinder` finds one and fails if missing, `ProductsSearcher` lists or finds nothing; naming rules: `forjar-clean-code`).
- Ports arrive through the constructor. No service locators or statics.
- Input: primitives or a command of primitives. Output: primitives or a response DTO (data only). Never a domain object.
- A write loads the aggregate, calls a behavior method, saves, publishes the recorded events.

```ts
class UserRegistrar {
  constructor(private repository: UserRepository, private eventBus: EventBus) {}

  async register(id: string, name: string, email: string): Promise<void> {
    const user = User.create(id, name, email);
    await this.repository.save(user);
    await this.eventBus.publish(user.pullDomainEvents());
  }
}
```

- Checks that need a repository (existence, uniqueness) live in the use case or a domain service, not in the aggregate.
- A command/query bus only if the project already has one or needs middleware or async execution.

## Entry points

Controllers, routes, CLI, consumers and subscribers are thin: parse, call a use case, serialize, translate errors.

- One controller per action when the framework allows: `ProductsPutController`.
- They never hold business logic nor build repositories or use cases: they resolve them from the composition root.
- Domain error → status lives here only (see `forjar-domain-modeling`).
- Ids come from the client (`PUT /products/{id}`) and the write returns nothing. An existing id follows `forjar-domain-modeling`. On a public anonymous endpoint a duplicate answers like a success.
- A subscriber lives in `infrastructure/`, receives the event and delegates to a use case (naming: `<Action>On<Event>` in `forjar-clean-code`; idempotency: `forjar-data-and-integration`). A periodic sweep asks a `*Searcher` for the items and calls the use case once per item, so each has its own transaction and failure.

## Composition root

- One place per deliverable binds each port to its adapter and builds the use cases (`compose.ts` or a container). Adding a use case includes registering it.
- Every constructor receives each dependency and datum from its caller, with no defaults: not use cases, not adapters (an in-memory adapter receives its seed), not the wiring function.
- Several deliverables compose the same contexts with different wiring.

## Collaboration between contexts

Never import another context's `domain` or `infrastructure`, nor re-export one of its errors.

**Asynchronous** (a reaction, a listing, a projection, a slow provider): a domain event carries the primitives of the fact so the consumer never calls back (event-carried state transfer, ECST). Keep the payload to the fact, not a dump of the aggregate. State the accepted delay.

**Synchronous** (a decision that needs the current value: a credit limit, stock, a price at payment):

1. **Public surface without internal exceptions.** The provider exposes a public use case that answers with plain data: `T | null` (`ProductPriceSearcher.search(id)`) or a structured result. It never returns its aggregates and never lets its own `DomainError` cross: no consumer catches by `error.name`.
2. **One port, one provider.** The consumer declares in its `domain/` a narrow port with the shape it needs (`CheckoutCatalog` returns `CatalogItem | null`, not `Product`). A port never combines two contexts. Fallbacks, combination and rejection live in the consumer's `domain/` or `application/` and are covered by unit tests: `null` becomes the consumer's own named error there.
3. **Pure 1:1 wiring in `compose.ts`.** The composition root binds the port to the provider's public use case with a 3–5 line mapping, no rule and no error handling:

```ts
const checkoutCatalog: CheckoutCatalog = {
  search: async (id) => {
    const item = await productPriceSearcher.search(id);
    return item && new CatalogItem(item.id, item.name, item.priceCents);
  },
};
```

4. **A named adapter only when earned.** Extract it only when the same mapping is reused by several deliverables or crosses the network. Name it by origin or transport (`CatalogCheckoutAdapter`, `HttpCheckoutCatalog`), with one provider and a pure 1:1 mapping. A network adapter lives in `infrastructure/`; an in-process one lives beside the composition root. Never a generic hop name such as `Application*`: the name says where the data comes from or how it travels.

Also:

- Each context models its own view of a foreign concept (`NotificationsRecipient` is not another context's `User`). Data to remember is copied at the moment of the fact (the order line stores the product's name and price), not resolved later with a join.
- A process across contexts that lasts days keeps its state in the one aggregate that owns it. Each step is a use case started by a person or a subscriber, undoing is a named action on that aggregate, and a deadline is a scheduled job over stuck aggregates. No saga or workflow engine until several contexts must compensate and none owns the state.
- A cycle between contexts means the aggregate belongs in the existing one.

## Shared kernel

Only generic pieces: `AggregateRoot`, `ValueObject`, `DomainEvent`, `EventBus`, `Clock`, `UuidGenerator`, `UnitOfWork`, `Criteria`, `Money`, and ids used by several contexts. `Criteria` (`Filters`, `Order`, optional pagination) lives in `shared/domain/` and its per-technology converter in `shared/infrastructure/` (repository query semantics `matching(criteria)`: `forjar-domain-modeling`; bound parameters: `forjar-data-and-integration`). No business rules; if in doubt, do not share it.
