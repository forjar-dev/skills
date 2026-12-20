# Pattern: feature-crud

Several screens or endpoints that read and write data, where validation is about format and the real rules live in the database, the framework or the other side of the API.

## Shape

```
src/
  features/<feature>/          # named by business noun: orders, products, invoices
    <feature>.routes.ts        # entry point: parse, call, serialize, map errors
    <feature>.service.ts       # one function per action, data in, data out
    <feature>.schema.ts        # input validation and types
    <feature>.queries.ts       # the only file that talks to the database
  shared/                      # only what at least two features really use
  app.ts                       # composition: build connections, register routes
tests/features/<feature>/
```

- One folder per feature. Everything a feature needs is next to it; a change to a feature touches one folder.
- The entry point holds no rule beyond input shape. Actions are plain functions that receive their connection or client as the first argument, built once in `app.ts`.
- Features never import each other's `queries` or tables. When one needs another's data, it calls that feature's exported functions (plain data in, plain data out) or reads it through its own query.
- Constraints belong in the database (`NOT NULL`, `UNIQUE`, `CHECK`, foreign keys). Translate the violation to one named error at the edge, never by reading engine codes in many places.
- Ids follow `forjar-domain-modeling` (client-generated when writes must be retried safely; creating with an existing id never overwrites).

## Tests

- Prove each action against the real database and the real HTTP layer: a request in, a status and body out. The feature is the unit.
- Replace only time, ids and external services. No mocks of your own functions, no mothers: a small builder per table is enough.
- Test the error mapping once per feature.

## Climb when

- The first invariant beyond format validation appears (a state machine, a limit that depends on other rows, money rules): move that rule into one named module and treat it as `modular`.
- Two features need to change together for one business reason, or share more than ids: merge or extract a module.
- A port needs a second adapter, or an external service must be replaced in tests: `hexagonal` for that area.

## Do not

- Add repositories, DTO mappers or interfaces over a single implementation.
- Put a rule in the controller "for now": give it a named function the moment a second place needs it.
- Share a `services/` folder across features: shared code must have two real users.
