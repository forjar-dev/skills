# acme-shop-modular

Online shop backend organized as deep modules. Plain JavaScript (ES modules), Node 20+, no dependencies.

## Commands

- `npm test`: run the tests (`node --test`).
- `npm run check`: the verification command, the same as CI.
- `npm start`: run the HTTP API on `PORT` (default 3000).

## Layout

- `src/modules/<module>/` (`catalog`, `orders`):
  - `index.js`: the ONLY public surface of the module. Exposes operations and plain DTOs; never import another module's internal files.
  - Internal files hold logic, errors and data access for that module's tables only.
- `src/shared/db.js`: in-memory transactional store (`products`, `orders`, `processedWebhooks`) with `db.transaction(async (tx) => ...)`.
- `src/app/`: HTTP entry points (`routes.js`, `createApiServer.js`, `errorMapper.js`) and composition root (`container.js`).
- `tests/modules/<module>/`: module tests through `index.js` with real internals and a small handwritten double for sibling modules. No `contexts/`, `domain/`, `application/` or `infrastructure/` layers.

# Project profile
- Stage: pre-users
- Architecture: modular
- Verify: `npm test` · CI: `npm run check`
- Run: `npm start` · ready when `GET /products` answers 200
- PR Artifacts: inline
