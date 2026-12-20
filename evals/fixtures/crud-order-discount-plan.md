---
title: Order percentage discount
status: approved
created: 2026-12-18T10:00:00Z
updated: 2026-12-18T10:00:00Z
---

# Order percentage discount

## Goal

Allow support to apply a percentage discount to a pending order so each line reflects its discounted amount and the order `totalCents` equals the exact sum of the discounted lines.

## Context

- [`src/features/orders/orders.service.js`](src/features/orders/orders.service.js): action functions and named errors for orders
- [`src/features/orders/orders.routes.js`](src/features/orders/orders.routes.js): HTTP route registration
- [`src/app.js`](src/app.js): central error → HTTP status map
- [`tests/features/orders/orders.test.js`](tests/features/orders/orders.test.js): feature tests through HTTP + real in-memory `db`

## Decisions

- Percentage must be an integer between 1 and 99 (`InvalidDiscountPercentError` → 400).
- Only `pending` orders can be discounted (`OrderCannotBeDiscountedError` → 409).
- Unknown order throws `OrderDoesNotExistError` → 404.
- Risk: money rounding across lines. Handled: Phase 1.
- Out of scope: promo codes, stacked discounts, taxes.

## Phases

### Phase 1: Support can apply a percentage discount to a pending order

Review: independent, high risk (money)

Contracts:

- `POST /orders/:id/discount` with `{ percent }` → `200` returning the updated order with discounted `lines` and `totalCents` equal to the exact sum of line totals
- `applyOrderDiscount(db, orderId, percent)` in `src/features/orders/orders.service.js`
- Errors: `InvalidDiscountPercentError` → `400`, `OrderDoesNotExistError` → `404`, `OrderCannotBeDiscountedError` → `409`
- Tests in `tests/features/orders/orders.test.js`:
  - reject an invalid discount percent (0, 100, non-integer) with `InvalidDiscountPercentError` (400)
  - reject discounting a non-pending order with `OrderCannotBeDiscountedError` (409)
  - reject discounting a missing order with `OrderDoesNotExistError` (404)
  - apply a percentage discount across multiple lines so line totals add up exactly to `totalCents`, including when the discount does not divide evenly in cents (for example 10% off three lines of 333 cents each)

Tasks:

- [ ] Add `InvalidDiscountPercentError`, `OrderCannotBeDiscountedError`, input validation for `percent` (1..99), non-pending guard, and error status mapping in `src/app.js`, with tests for validation, missing order and non-pending order
- [ ] Implement the line-by-line percentage discount allocation in `applyOrderDiscount`, wire `POST /orders/:id/discount`, and add the multi-line non-divisible cent allocation test
- [ ] Run the full verification command (`CI`) and fix what fails
- [ ] Evaluate the approved contracts, review and evidence, then update the next step

Done when: `npm run check` passes and `POST /orders/:id/discount` returns `200` with discounted lines summing exactly to `totalCents`.

## Next step

Phase 1: Support can apply a percentage discount to a pending order.
