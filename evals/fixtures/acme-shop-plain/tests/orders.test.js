import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { Readable } from "node:stream";
import { createStore } from "../src/store.js";
import { OrderDoesNotExistError, createOrder, findOrder } from "../src/orders.js";
import { createHandler } from "../src/main.js";

function call(handler, method, path, body) {
  const raw = body === undefined ? [] : [Buffer.from(JSON.stringify(body), "utf8")];
  const request = Readable.from(raw);
  request.method = method;
  request.url = path;
  request.headers = { "content-type": "application/json" };
  return new Promise((resolve, reject) => {
    let status = 200;
    const chunks = [];
    const response = {
      writeHead(code) {
        status = code;
        return this;
      },
      end(chunk) {
        if (chunk !== undefined) chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(String(chunk)));
        const text = Buffer.concat(chunks).toString("utf8");
        resolve({ status, body: text === "" ? null : JSON.parse(text) });
      },
    };
    handler(request, response).catch(reject);
  });
}

describe("shop orders (plain)", () => {
  it("creates and retrieves a pending order through HTTP", async () => {
    const store = createStore();
    const handler = createHandler(store);

    const created = await call(handler, "PUT", "/orders/ord-1", {
      shopperEmail: "ada@example.com",
      totalCents: 2500,
      currency: "EUR",
    });
    assert.equal(created.status, 201);
    assert.equal(created.body.status, "pending");

    const fetched = await call(handler, "GET", "/orders/ord-1");
    assert.equal(fetched.status, 200);
    assert.equal(fetched.body.totalCents, 2500);
  });

  it("returns 404 with OrderDoesNotExistError when an order is missing", async () => {
    const store = createStore();
    const handler = createHandler(store);

    assert.throws(() => findOrder(store, "missing"), OrderDoesNotExistError);
    const res = await call(handler, "GET", "/orders/missing");
    assert.equal(res.status, 404);
    assert.equal(res.body.error.type, "OrderDoesNotExistError");
  });

  it("rolls back store changes when a transaction throws", async () => {
    const store = createStore();
    await createOrder(store, { id: "ord-1", shopperEmail: "ada@example.com", totalCents: 1000, currency: "EUR" });

    await assert.rejects(
      store.transaction(async (tx) => {
        tx.orders.get("ord-1").status = "paid";
        throw new Error("boom");
      }),
      /boom/,
    );

    assert.equal(findOrder(store, "ord-1").status, "pending");
  });
});
