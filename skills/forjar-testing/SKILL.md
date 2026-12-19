---
name: forjar-testing
description: "Load before writing, changing or reviewing a test, choosing a test level, mocking or replacing a dependency or building test data, even for a one-line question. Rigor follows the architecture pattern: plain and CRUD test behavior, hexagonal adds mothers and port doubles. Differs from common practice."
---

# Testing

TypeScript-like notation is only an illustration. If the project already has tests, copy their exact shape (test base, mocks, mothers, names).

## Testing by architecture pattern

Read `Architecture:` in the Project profile (see `forjar-workflow`). Do not impose the rigor of a higher pattern on a lower one.

| Pattern | Unit of test | Doubles | Data | Levels |
|---|---|---|---|---|
| `plain` | The function or command, with real inputs and outputs | Only the slow or non-deterministic (network, clock) | Inline literals | Behavior tests, nothing else |
| `feature-crud` | The feature through its real HTTP layer and database | Time, ids, external services | A small builder per table | Feature tests, one error-mapping test per feature |
| `modular` | The module's public interface, with its real internals | Other modules' interfaces (small handwritten doubles) and external services | Builders; mothers once a module has real aggregates | Module tests, one acceptance test per cross-module flow |
| `hexagonal` | The use case, with the real domain | Your own ports, with intent mocks | Object Mothers | The full pyramid below |

The rest of this guide is the `hexagonal` rigor. What holds everywhere: test behavior at the lowest level that proves it, never mock what you do not own, a bug starts with a reproducing test; when its cause is unknown, `forjar-diagnose` first, and no sleeps.

## What to test and where

| Level | Unit under test | Real | Replaced | Location |
|---|---|---|---|---|
| Unit | A use case, through its public API | Aggregates, value objects, domain services | Ports: repositories, event bus, clock, id generator, gateways | `tests/<context>/<module>/application/<action>/` |
| Unit | A subscriber, through `subscribedTo()` and `on()` | The subscriber, its use case, aggregates | The same ports | `tests/<context>/<module>/infrastructure/` |
| Integration | An adapter (repository, bus, client) | The real technology: test database, broker | Nothing | `tests/<context>/<module>/infrastructure/` |
| Acceptance | An endpoint or a flow that crosses contexts | The whole wired application, real database | Only time, ids and current user | `tests/app/` or `tests/acceptance/` |

Rules: the test tree mirrors `src`.

- Domain classes are covered through use cases. Prove each behavior once, at the lowest level that can prove it.
- At least one test per use case, plus cases from equivalence partitions and boundary values. No browser E2E by default in backend; between services use contract tests. No coverage target: every use case, subscriber and adapter has its test.

## Unit test of a use case

```ts
describe("UserRegistrar should", () => {
  const repository = new MockUserRepository();
  const eventBus = new MockEventBus();
  const registrar = new UserRegistrar(repository, eventBus);

  it("register a valid user", async () => {
    const user = UserMother.create();

    repository.shouldSave(user);
    eventBus.shouldPublish([UserRegisteredDomainEventMother.fromUser(user)]);

    await registrar.register(...primitivesOf(user));
  });
});
```

- Real use case, real domain collaborators, replaced ports. Assert the outcome at the boundaries: "this aggregate was saved", "this event was published", "this error was thrown". Do not assert which private method was called.
- Compare events by content, ignoring `eventId` and date. Never mock an aggregate or a value object. Error case: prepare the port (`repository.shouldSearchAndReturnNull(id)`) and expect the specific domain error.

## Unit test of a subscriber

```ts
describe("CreateWelcomeNotificationOnUserRegistered should", () => {
  it("subscribe to the user registered event", () => {
    expect(subscriber().subscribedTo()).toEqual(["acme.shop.user.registered"]);
  });

  it("create the notification once when the event arrives twice", async () => {
    const repository = new MockNotificationRepository();
    const event = UserRegisteredDomainEventMother.create();
    const notification = NotificationMother.welcomeFor(event); // id derived from the event

    repository.shouldSave(notification);
    await subscriber(repository).on(event);
    repository.shouldFailSavingAsAlreadyExisting(notification);
    await subscriber(repository).on(event); // already there counts as done
  });
});
```

- Each subscriber has its own test, including doing nothing on a repeated event. Build the real subscriber around the real use case and replace only the ports.
- For a subscriber that creates, deduplication comes from an id derived from the event and a `save` the database rejects when the id exists, not from a search before saving or a sender double.

## Object Mothers

All test data comes from mothers. Never build aggregates, events or DTOs by hand inside a test. Create the aggregate's mother with its first test, not with the second.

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

- One mother per aggregate, value object, event, command and response DTO, layered: random primitives (`UuidMother`, `WordMother`) → value objects → aggregates → events and commands.
- Methods: `create(overrides?)` with valid defaults (the optional overrides are the one allowed exception to "no default parameters"), and named variants for the interesting cases: `withTooLongName()`, `invalid()`, `fromUser(user)` (the event that aggregate would emit), `fromCommand(command)`.
- A test names only what matters to it: `UserMother.create({ name: "..." })`.
- Boundary variants use domain constants, not copied magic numbers. Mothers live in `tests/.../domain/` and evolve with the model in one place. Trivial ids and value objects may be built directly.

## Test doubles

- Replace your own ports, not third-party libraries: do not mock the SQL driver or HTTP client, test the adapter against the real technology.
- The mock is a class that implements the domain port (`MockUserRepository implements UserRepository`), with setup methods in intent language: `shouldSave(user)`, `shouldSearch(user)`, `shouldSearchAndReturnNull(id)`, `shouldPublish(events)`. Verification lives inside the mock, not scattered through the test.
- A generic mock helper with the same vocabulary is equivalent. No module or inline mocks for domain dependencies, except the composition root boundary in route tests.
- Prefixes: `Mock*` (verifies calls), `InMemory*`/`Fake*` (simplified working implementation), `Dummy*` (filler).
- Mocks live only in test code; an `InMemory*` may live in production for local development.
- Control time and server-generated ids through ports (`Clock`, `UuidGenerator`). Client-sent ids come from a mother. Random data uses a fixed seed.

## Integration test of an adapter

- One class per adapter (`PostgresUserRepository should`): save, return null for a non-existing id, return an existing one equal to what was saved.
- Real test database, never the development one, cleaned between tests. Prepare data with mothers and the repository, no handwritten SQL; for data with no `save`, use an "arranger" (`givenUsers(...)`).
- Same cases for every implementation of a port. Async effects: bounded retries (`eventually`).

## Acceptance test

- A few: one per user goal that crosses the whole wiring, plus one that pins the error mapping. Real request, real application.
- Assert HTTP status and body, including the error `type`: it pins the client's contract.
- Cover happy path, input validation and error → status mapping; business rules are already in the use case tests. Gherkin or plain protocol steps (`Given I send a PUT request to ... Then the response status code should be 201`).

## Frontend and names

- UI tests query by role, label or visible text, with the network replaced at the boundary (see `forjar-frontend`).
- Names are a behavior sentence in business language: `describe("UserRegistrar should")` + `it("register a valid user")`, or the class `UserRegistrarShould` with `register_a_valid_user`. Use the idiom of the language, uniformly.
- File: the unit's name plus the language's test suffix. Arrange → act → assert, unlabeled.

## Workflow

1. TDD per use case: a test sentence per business rule, then the use case test and its mothers, the domain objects, the use case, until green. The repository implementation and its test come last.
2. Bug: a reproducing test first. Refactor: existing tests are not touched to make it pass; if they must change, it is a behavior change.

## What to avoid

- Mocking domain objects or anything you do not own; testing private methods; asserting only that a mock was called.
- Shared mutable fixtures, repeated handwritten data, fixed waits, one behavior proved at three levels.
