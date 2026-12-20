# acme-shop

Online shop backend. Plain JavaScript (ES modules), Node 20+, no dependencies.

## Commands

- `npm test`: run the tests (`node --test`).
- `npm run check`: the verification command, the same as CI.
- `npm start`: run the HTTP API on `PORT` (default 3000), with in-memory adapters.

## Layout

- `src/contexts/<context>/<module>/{domain,application,infrastructure}`
  - `catalog/products`: create, find, rename, change price, change stock (records `ProductStockChanged`), search.
  - `shop/carts` and `shop/orders`: open a cart, find and empty a cart (`CartFinder`, `CartEmptier`), add and remove items, place an order (copies name and price at that moment). `shop/shared` holds what the shop needs from the catalog (the `ShopCatalog` port); `shop/orders` collaborates with `shop/carts` through its own `OrderCarts` port. Each port has one provider and is wired 1:1 in `container.js` to that provider's public use case (`ProductPriceSearcher`, `CartSearcher`, `CartEmptier`), which answers plain data or `null`.
  - `notifications`: `shared` holds `EmailSender` (with an in-memory adapter) and `RecipientEmail`; `order-confirmations` (`domain`, `application`, `infrastructure`) models `OrderConfirmation` and emails the shopper when an order is placed.
  - `shared`: `AggregateRoot`, `DomainEvent`, `DomainError`, `Uuid`, `Money`, `Clock`, `EventBus` and their adapters.
- `src/apps/api/`: `node:http` entry point. `routes.js` calls use cases directly, `ErrorStatusMapper.js` maps domain errors to statuses, `container.js` is the composition root.
- `tests/` mirrors `src/`. Test data comes from Object Mothers in `tests/.../domain/`. Ports are replaced by handwritten mocks (`Mock*` with `should*` setup methods). `tests/apps/api/` has the acceptance test.
- Plans live in `.agents/plans/`.

## Conventions

Documents in `docs/conventions/`. Read only the one that applies.

## Event-Carried State Transfer (ECST) Contracts

Domain events carry scoped business-fact primitives so subscribers can react or update local read copies without calling back synchronously:

- `OrderPlacedDomainEvent` (`acme.shop.order.placed`): `{ shopperEmail, totalCents, currency, lines }` (`aggregateId` = order id).
- `ProductStockChangedDomainEvent` (`acme.catalog.product.stock_changed`): `{ stock }` (`aggregateId` = product id).

# Project profile
- Stage: pre-users
- Architecture: hexagonal
- Verify: `npm test` · CI: `npm run check`
- Run: `npm start` · ready when `GET /products` answers 200
- PR Artifacts: inline
