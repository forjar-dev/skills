---
name: forjar-clean-code
description: "Load before answering whether a name, signature, parameter, boolean flag, default value, interface, wrapper or abstraction is fine, or when diagnosing smells, duplication or refactoring steps, in any language. Not for domain modeling, tests, UI state, repo rules or phase evaluation. Differs from common practice."
---

# Clean code

## Priorities (simple design)

In this order:

1. **Pass the tests.** Without a safety net you do not refactor.
2. **Reveal intent.** Business names, one level of abstraction per function.
3. **No duplication** of the same concept.
4. **Minimal elements.** Nothing that is not used today.

Stopping criterion: the code is good enough when you could come back to it in six months and understand it. Do not keep polishing after that.

## Names

- English, with the business words (ubiquitous language). If the business says "ban", the method is `ban`, not `block`.
- No abbreviations or single letters (`exception`, not `e`; `connection`, not `conn`). Established exceptions: `Id`, `Dto`, `Url`.
- Do not repeat the context: inside `UsersController`, `repository`, not `userRepository`.
- **Domain concepts, entities and types**: nouns (`Booking`, `DateRange`, `ProductName`).
- **Actions, use cases and subscribers** follow the architecture pattern: in `plain` and `feature-crud`, plain functions named verb + noun (`registerUser`, `renameProduct`) grouped by feature; in `modular`, cohesive operations exposed on the module's public interface; in `hexagonal`, one use-case class per action named as an agent noun (`UserCreator`, `ProductFinder`, `WelcomeEmailSender`, `ProductsCounterIncrementer`) and subscribers named `<Action>On<Event>` (`SendWelcomeEmailOnUserRegistered`).
- **Forbidden as empty**: `Manager`, `Helper`, `Util(s)`, `Processor`, generic `Handler`, `Data`, `Info`.
- **Suffixes that stay** when the pattern uses that role: `Repository`, `Controller`, `Request`/`Response`, `Gateway`, `Error` (and in `hexagonal`: `DomainEvent`, `Mother`).
- **Interfaces**: the role name (`UserRepository`, `PasswordHasher`, `EventBus`). No `I` prefix, no `Interface` suffix.
- **Implementations**: technology or characteristic as prefix (`PostgresUserRepository`, `InMemoryEventBus`, `RandomUuidGenerator`). Never `Impl`.
- **Booleans**: `is*`/`has*` in positive form (`hasPlacedAnyOrder`, not `hasNotPlacedAnyOrder`).
- **Guards**: `ensure*` and they throw (`ensureUserDoesNotExist`).
- **Queries**: `search` may find nothing, `find` throws if it does not exist. Do not use `get` for something that can fail.
- **Collections**: plural (`users`, `orderLines`).
- **Constants**: a name with meaning and unit (`SHIPPING_ESTIMATION_IN_BUSINESS_DAYS`). No magic numbers.

## Functions and methods

- One level of abstraction per function. The public method reads as a list of named steps, and the details go in private methods.
- Guard clauses and early return. No `else` after a `return`. No nested conditionals when a guard flattens them.
- No boolean flag arguments: two methods named by intent (`createUser` / `createAdmin`).
- No default parameters: the caller passes everything explicitly, constructors included (apply this according to the language idiom and the project convention). The one exception is test data: a test-data builder's (or in `hexagonal`, an Object Mother's) optional overrides (`buildOrder({ status })` or `UserMother.create({ name })`) exist so a test names only what it cares about.
- Few parameters. When the signature looks like a form, group into a request object or value objects (`DateRange`, `Money`).
- Tell, don't ask: do not pull data out of an object to decide outside it. Ask the object to do it (`user.addToSavedProducts(product)`). Do not chain accesses through several objects.
- Separate query from command: a function returns data or changes state, not both.
- Do not return `null`, `false` or codes to signal a failure. Legitimate absence: an explicit optional type. Failure: a named error.
- Explicit types in public signatures, including the return. No wildcard types (`any`, `mixed`, `Object`).

## Classes

- Closed to inheritance by default (`final`/`sealed`) unless designed to be extended.
- Immutable by default: read-only fields, records, value objects.
- Minimal visibility: private by default, opened only when needed.
- Composition before inheritance. A base class only for a truly shared algorithm. If inheritance only reuses code, inject a collaborator.
- No mutable static state or singletons. Static is reserved for named constructors and pure functions.
- No setters. State changes through methods with business names.
- Named constructors when there is more than one way to create or creation has meaning (`Product.create`, `Price.fromCents`).
- Dependencies through the constructor, against the role and not the concrete implementation.
- Small: one reason to change. As a guide, a method over about 35 lines or a class with more than about 10 methods calls for extraction.

## Comments

- Document code with names. Keep a comment only for a **why** the code cannot express (an external limitation, a temporary decision, a forced workaround); to explain a block, extract a function with that name.

## Duplication and abstractions

- Remove literal and structural duplication **of the same concept**.
- Two identical fragments that represent different concepts (the price calculation of an order and of an invoice, in different modules or contexts) are **not** unified: they will change for different reasons. Do not apply DRY across modules or contexts.
- YAGNI. Do not create: an interface per class, a factory for a single class, repository methods nobody calls, unused states or enums, "just in case" parameters.
- **Deletion test** (shared with `forjar-architecture`): imagine deleting the class, wrapper or layer. If the complexity vanishes, it was pass-through: delete it. If it reappears in several callers, it earns its place. A wrapper with one caller and no rule of its own (a class that only forwards to a library, a function that only calls another) fails it.
- An interface is justified when it crosses an input/output boundary (which is also what tests replace) or when there is real variation. Wanting to replace anything else in a test means the test is at the wrong level.
- Three real cases before generalizing.

## Smell → refactoring

| Smell | Refactoring | Result |
|---|---|---|
| Complex condition | Extract to a boolean or named method | `if (qualifiesForFreeShipping)` |
| Primitive obsession | Value object or validated type | `EmailAddress` |
| Data clump | Composite type or value object | `DateRange(start, end)` |
| Data class without behavior | Move behavior to the data | Rich model |
| Large class | Extract cohesive unit or collaborator | Injected collaborators |
| `switch`/`if` on a type code | Polymorphism: subclasses or strategy | Adding a type = adding a class |
| Dependency created inside (`new` of external I/O) | Injection, then inversion when earned | Depends on the role |
| Error codes | Named error | `DiscountOverMaxError` |

## How to refactor

- Small steps, one refactoring each, tests green between steps.
- Tests are the fixed specification: do not change them to make the refactor pass. If they change, it is a behavior change and goes in a separate step and commit.
- If there are no tests, first pin the current behavior with characterization tests.

## Design patterns

A pattern only when its force exists today: variation by type that keeps growing or chosen at runtime (strategy), operations that depend on state (state), a side effect to decouple (events), a concern around a port or boundary (decorator).
