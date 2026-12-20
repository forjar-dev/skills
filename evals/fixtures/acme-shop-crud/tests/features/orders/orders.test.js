import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { createDb } from "../../../src/db.js";
import { createAppHandler } from "../../../src/app.js";
import { buildCustomer, buildOrder, sendRequest } from "../../support/builders.js";

describe("orders feature (feature-crud)", () => {
  it("creates and retrieves a pending order for an existing customer", async () => {
    const db = createDb();
    const handler = createAppHandler(db);
    const customer = buildCustomer();
    const order = buildOrder();

    assert.equal((await sendRequest(handler, "PUT", `/customers/${customer.id}`, customer)).status, 201);
    const created = await sendRequest(handler, "PUT", `/orders/${order.id}`, order);
    assert.equal(created.status, 201);
    assert.equal(created.body.totalCents, 2400);
    assert.equal(created.body.status, "pending");

    const fetched = await sendRequest(handler, "GET", `/orders/${order.id}`);
    assert.equal(fetched.status, 200);
    assert.equal(fetched.body.shopperEmail, customer.email);
  });

  it("maps feature errors to HTTP statuses", async () => {
    const db = createDb();
    const handler = createAppHandler(db);

    const missingOrder = await sendRequest(handler, "GET", "/orders/missing");
    assert.equal(missingOrder.status, 404);
    assert.equal(missingOrder.body.error.type, "OrderDoesNotExistError");

    const missingCustomer = await sendRequest(handler, "PUT", "/orders/ord-1", buildOrder());
    assert.equal(missingCustomer.status, 404);
    assert.equal(missingCustomer.body.error.type, "CustomerDoesNotExistError");

    const badOrder = await sendRequest(handler, "PUT", "/orders/ord-1", buildOrder({ lines: [] }));
    assert.equal(badOrder.status, 400);
    assert.equal(badOrder.body.error.type, "InvalidOrderInputError");
  });
});
