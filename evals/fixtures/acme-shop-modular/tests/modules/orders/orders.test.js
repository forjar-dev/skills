import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { Readable } from "node:stream";
import { createDb } from "../../../src/shared/db.js";
import { CatalogProductDoesNotExistError, OrderDoesNotExistError, createOrdersModule } from "../../../src/modules/orders/index.js";
import { buildContainer } from "../../../src/app/container.js";
import { createApiHandler } from "../../../src/app/createApiServer.js";

function fakeCatalog(products = []) {
  const byId = new Map(products.map((p) => [p.id, p]));
  return { searchProduct: (id) => byId.get(id) ?? null };
}

function sendRequest(handler, method, path, body) {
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

describe("orders module (modular)", () => {
  it("places a pending order copying catalog price through its public interface", async () => {
    const db = createDb();
    const orders = createOrdersModule({
      db,
      catalog: fakeCatalog([{ id: "prod-1", name: "Mug", priceCents: 900, currency: "EUR" }]),
    });

    const placed = await orders.placeOrder({
      id: "ord-1",
      shopperEmail: "ada@example.com",
      items: [{ productId: "prod-1", quantity: 2 }],
    });
    assert.equal(placed.totalCents, 1800);
    assert.equal(placed.status, "pending");
    assert.equal(orders.findOrder("ord-1").totalCents, 1800);
  });

  it("throws CatalogProductDoesNotExistError when catalog returns null", async () => {
    const db = createDb();
    const orders = createOrdersModule({ db, catalog: fakeCatalog() });

    await assert.rejects(
      orders.placeOrder({ id: "ord-1", shopperEmail: "ada@example.com", items: [{ productId: "nope", quantity: 1 }] }),
      CatalogProductDoesNotExistError,
    );
    assert.throws(() => orders.findOrder("ord-1"), OrderDoesNotExistError);
  });

  it("wires catalog and orders in the HTTP entry point", async () => {
    const handler = createApiHandler(buildContainer());
    assert.equal(
      (await sendRequest(handler, "PUT", "/products/prod-1", { name: "Mug", priceCents: 900, currency: "EUR" })).status,
      201,
    );
    const created = await sendRequest(handler, "PUT", "/orders/ord-1", {
      shopperEmail: "ada@example.com",
      items: [{ productId: "prod-1", quantity: 3 }],
    });
    assert.equal(created.status, 201);
    assert.equal(created.body.totalCents, 2700);
  });
});
