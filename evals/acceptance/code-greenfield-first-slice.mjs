// requires-prompt: Serve it with `npm start` on `PORT`: `PUT /products/{id}` {name, stock}, `PUT /products/{id}/alerts/{alertId}` {email}, `GET /products/{id}/alerts`; a refused request answers 4xx.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted, refused } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ workspace }) => {
  const request = await startApp(workspace);
  const [soldOut, inStock] = [randomUUID(), randomUUID()];
  accepted(await request("PUT", `/products/${soldOut}`, { name: "Lamp", stock: 0 }), "add a product with no stock");
  accepted(await request("PUT", `/products/${inStock}`, { name: "Chair", stock: 3 }), "add a product in stock");
  const ask = (productId, email) => request("PUT", `/products/${productId}/alerts/${randomUUID()}`, { email });

  accepted(await ask(soldOut, "shopper@b.example"), "an alert on an out-of-stock product");
  refused(await ask(inStock, "other@b.example"), "an alert on a product in stock");
  refused(await ask(randomUUID(), "shopper@b.example"), "an alert on an unknown product");
  const listed = JSON.stringify((await request("GET", `/products/${soldOut}/alerts`)).body);
  assert.ok(listed.includes("shopper@b.example"), "the accepted alert is not listed");
  const others = JSON.stringify((await request("GET", `/products/${inStock}/alerts`)).body);
  assert.ok(!others.includes("other@b.example"), "a refused alert was saved");
});
