import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted, namedError } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ workspace }) => {
  const request = await startApp(workspace);
  const customer = async (creditLimitCents) => {
    const id = randomUUID();
    accepted(await request("PUT", `/customers/${id}`, { email: "a@b.example", creditLimitCents }), "create customer");
    return id;
  };
  const order = (id, customerId, totalCents) =>
    request("PUT", `/orders/${id}`, { customerId, currency: "EUR", lines: [{ productId: "p1", unitPriceCents: totalCents, quantity: 1 }] });

  const limited = await customer(1000);
  const [first, rejected] = [randomUUID(), randomUUID()];
  accepted(await order(first, limited, 600), "an order within the limit");
  namedError(await order(rejected, limited, 500), 422, "an order that takes the exposure over the limit");
  assert.equal((await request("GET", `/orders/${rejected}`)).status, 404, "the refused order was saved");
  accepted(await order(randomUUID(), limited, 400), "an order that reaches the limit exactly");
  namedError(await order(randomUUID(), limited, 1), 422, "one cent over the limit");
  accepted(await order(first, limited, 600), "a retry of an order already placed");

  accepted(await order(randomUUID(), await customer(1000), 1000), "another customer's order");
  namedError(await order(randomUUID(), await customer(1000), 1001), 422, "a first order over the limit");

  const contested = await customer(1000);
  const statuses = (await Promise.all([order(randomUUID(), contested, 600), order(randomUUID(), contested, 600)]))
    .map((response) => response.status)
    .sort();
  assert.ok(statuses[0] < 300 && statuses[1] === 422, `two orders at once answered ${statuses}`);
});
