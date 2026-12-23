---
name: forjar-testing
description: "Load before writing or reviewing a test, choosing a test level, mocking or replacing a dependency or building test data, even for a one-line question. Rigor follows the architecture pattern: plain and CRUD test behavior, hexagonal adds mothers and port doubles. Differs from common practice."
---

# Testing

TypeScript-like notation is only an illustration. If the project already has tests, copy their exact shape (test base, doubles, builders or mothers, names).

## Testing by architecture pattern

Read `Architecture:` in the Project profile (see `forjar-workflow`). Do not impose the rigor of a higher pattern on a lower one. In `Stage: prototype`, every level and rule here covers only what the experiment must prove (`forjar-implement` step 3).

| Pattern | Unit of test | Doubles | Data | Levels |
|---|---|---|---|---|
| `plain` | The function or command, with real inputs and outputs | Only the slow or non-deterministic (network, clock) | Inline literals | Behavior tests, nothing else |
| `feature-crud` | The feature through its real HTTP layer and database | Time, ids, external services | A small builder per table | Feature tests, one error-mapping test per feature |
| `modular` | The module's public interface, with its real internals | Other modules' interfaces (small handwritten doubles) and external services | Builders; Object Mothers once a module has real aggregates | Module tests, one acceptance test per cross-module flow |
| `hexagonal` | The use case, with the real domain | Your own ports, with intent mocks (`Mock*`) | Object Mothers | The hexagonal pyramid below |

## Rules that hold in every pattern

- **The test pyramid:** prove each behavior **once, at the lowest level that can prove it**, without repeating the same rule at higher levels. Build a wide base of fast unit, module or feature tests (covering equivalence partitions and boundary values), focused integration tests against real storage/external tech, and only **a few acceptance tests** — one per user goal that crosses the full wiring, plus one pinning error → status mapping (asserting status and error `type`). No coverage target; no browser E2E by default in backend (use contract tests between services).
- **Never mock what you do not own** (no mocking the SQL driver, ORM or HTTP client: test persistence and clients against the real test database or technology, cleaned between tests) and **never mock domain objects**.
- **Test data:** use the minimum helper that keeps test intent readable — inline literals in `plain`, small table builders in `feature-crud`, builders in `modular` (Object Mothers in `hexagonal`, or in `modular` once a module has real aggregates). A test names only what matters to it. No shared mutable fixtures.
- **Doubles:** replace only slow/non-deterministic boundaries, external services, sibling module interfaces (`modular`) or own ports (`hexagonal`). Assert outcomes at boundaries, never internal/private calls. Prefixes: `InMemory*`/`Fake*` (working stand-in; may live in production for local dev), `Dummy*` (filler); verifying doubles live only in test code.
- **Determinism:** control time and server-generated ids through injected boundaries, use a fixed seed for randomness, and **never use sleeps** (for async effects, use bounded retries / `eventually`).
- **Redelivery and concurrency:** every event consumer or webhook handler has a test proving a duplicate delivery has no second effect; race-sensitive writes have a concurrent test.
- **Bugs and workflow:** a bug starts with a reproducing test; when its cause is unknown, `forjar-diagnose` first. Start each change with test sentences per business rule, then write tests and code at the pattern's unit until green.
- **Names and structure:** names are behavior sentences in business language (`describe("<unit> should")` + `it("<behavior>")`, or `UserRegistrarShould` / `register_a_valid_user`), arrange → act → assert unlabeled; the test tree mirrors `src/`. UI tests: `forjar-frontend`.

## Hexagonal rigor (and modular with aggregates)

### Pyramid shape and paths

| Level | Unit under test | Real | Replaced | Location |
|---|---|---|---|---|
| Unit | A use case, through its public API | Aggregates, value objects, domain services | Ports: repositories, event bus, clock, id generator, gateways | `tests/<context>/<module>/application/<action>/` |
| Unit | A subscriber, through `subscribedTo()` and `on()` | The subscriber, its use case, aggregates | The same ports | `tests/<context>/<module>/infrastructure/` |
| Integration | An adapter (repository, bus, client) | The real technology: test database, broker | Nothing | `tests/<context>/<module>/infrastructure/` |
| Acceptance | An endpoint or cross-context flow | The whole wired application, real database | Only time, ids and current user | `tests/app/` or `tests/acceptance/` |

### Use case and subscriber tests

- **Use case unit test:** real use case, real domain collaborators, replaced ports. Assert outcomes at boundaries ("saved this aggregate", "published these events", "threw this domain error"). Compare events by content, ignoring `eventId` and `occurredOn`. Domain classes are covered through use cases.
- **Subscriber unit test:** build the real subscriber around its real use case, replace only ports, and cover `subscribedTo()`, happy path, and doing nothing on a repeated event. For a subscriber that creates, deduplication comes from an id derived from the event and a `save` rejecting an existing id, not from a search before saving or a sender double.
- **Adapter integration test:** one suite per adapter (`PostgresUserRepository should`): save, return null for missing id, return existing equal to saved; same cases for every implementation of a port. Prepare data with mothers and the repository (or an arranger `givenUsers(...)`), no handwritten SQL.
- **TDD per use case:** test sentences per business rule, then use case test and mothers, domain objects, use case until green; adapter implementation and its test last.

### Object Mothers

In `hexagonal` (and `modular` modules with real aggregates), all test data for aggregates, value objects, events, commands and response DTOs comes from Object Mothers — never build them by hand inside a test. Create the aggregate's mother with its first test, not the second.

```ts
class UserMother {
  static create(params?: Partial<UserPrimitives>): User {
    return User.fromPrimitives({
      id: UserIdMother.create().value,
      name: UserNameMother.create().value,
      email: EmailAddressMother.create().value,
      ...params,
    });
  }
}
```

- Layered: random primitives (`UuidMother`, `WordMother`) → value objects → aggregates → events and commands.
- Methods: `create(overrides?)` with valid defaults (the optional overrides are the one allowed exception to "no default parameters"), and named variants (`withTooLongName()`, `invalid()`, `fromUser(user)`, `fromCommand(command)`).
- Boundary variants use domain constants, not copied magic numbers. Mothers live in `tests/.../domain/` and evolve with the model in one place. Trivial ids and value objects may be built directly. Client-sent ids come from a mother.

### Port doubles (`Mock*`)

- The mock is a class that implements the domain port (`MockUserRepository implements UserRepository`, prefix `Mock*`), with setup methods in intent language: `shouldSave(user)`, `shouldSearch(user)`, `shouldSearchAndReturnNull(id)`, `shouldPublish(events)`. Verification lives inside the mock, not scattered through the test.
- A generic mock helper with the same vocabulary is equivalent. No module or inline mocks for domain dependencies, except the composition root boundary in route tests.
- Control time and server-generated ids through ports (`Clock`, `UuidGenerator`).
