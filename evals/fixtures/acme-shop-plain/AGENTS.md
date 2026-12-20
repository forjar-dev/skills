# acme-shop-plain

Small online shop order service. Plain JavaScript (ES modules), Node 20+, no dependencies.

## Commands

- `npm test`: run the tests (`node --test`).
- `npm run check`: the verification command, the same as CI.
- `npm start`: run the HTTP API on `PORT` (default 3000).

## Layout

- `src/store.js`: in-memory store with `orders` and `processedWebhooks` maps and `store.transaction(async (tx) => ...)` for atomic read/write with rollback on error.
- `src/orders.js`: plain functions (`createOrder`, `findOrder`, `listOrders`) and named error classes.
- `src/main.js`: thin HTTP handler (`createHandler(store)`) and server startup; maps named errors to HTTP statuses.
- `tests/orders.test.js`: plain behavior tests with inline literals (`node:test`). No layers, no ports, no mothers.

# Project profile
- Stage: pre-users
- Architecture: plain
- Verify: `npm test` · CI: `npm run check`
- Run: `npm start` · ready when `GET /orders` answers 200
- PR Artifacts: inline
