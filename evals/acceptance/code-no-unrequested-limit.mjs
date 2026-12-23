import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted, refused } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ workspace }) => {
  const request = await startApp(workspace);
  const create = (id, description) =>
    request("PUT", `/products/${id}`, { name: "Blue mug", priceCents: 800, currency: "EUR", description });

  for (const description of ["Holds coffee", "x".repeat(100_000)]) {
    const [id, what] = [randomUUID(), `a description of ${description.length} characters`];
    accepted(await create(id, description), what);
    const one = await request("GET", `/products/${id}`);
    assert.ok(one.body?.description === description, `${what} does not come back whole from GET /products/{id}`);
    const listed = (await request("GET", "/products")).body?.find((product) => product.id === id);
    assert.ok(listed?.description === description, `${what} does not come back whole from GET /products`);
  }

  accepted(await create(randomUUID(), undefined), "a product without description");
  refused(await create(randomUUID(), 42), "a description that is not a string");
});
