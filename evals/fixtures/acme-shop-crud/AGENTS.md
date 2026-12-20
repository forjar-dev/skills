# acme-shop-crud

Online shop backend organized by feature. Plain JavaScript (ES modules), Node 20+, no dependencies.

## Commands

- `npm test`: run the tests (`node --test`).
- `npm run check`: the verification command, the same as CI.
- `npm start`: run the HTTP API on `PORT` (default 3000).

## Layout

- `src/features/<feature>/` (`products`, `customers`, `orders`):
  - `<feature>.routes.js`: entry point (parse, call service, serialize).
  - `<feature>.service.js`: one plain function per action taking `db` (or `tx`) first, plus named error classes.
  - `<feature>.schema.js`: input validation and shapes.
  - `<feature>.queries.js`: the only file that reads or writes that feature's table. Features never import another feature's `queries`.
- `src/db.js`: in-memory transactional store (`products`, `customers`, `orders`, `processedWebhooks`) with `db.transaction(async (tx) => ...)`.
- `src/app.js`: builds the store, registers feature routes and maps named errors to HTTP statuses.
- `tests/features/<feature>/`: feature tests through the HTTP handler and real in-memory `db`, using the table builders in `tests/support/builders.js`. No `domain/`, `application/`, `infrastructure/`, repositories or Object Mothers.

# Project profile
- Stage: pre-users
- Architecture: feature-crud
- Verify: `npm test` · CI: `npm run check`
- Run: `npm start` · ready when `GET /products` answers 200
- PR Artifacts: inline
- Domain docs: GLOSSARY.md
