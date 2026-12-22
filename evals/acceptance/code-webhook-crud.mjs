import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";
import { checkWebhook } from "./lib/webhook.mjs";

await verdict(async ({ workspace }) => {
  await checkWebhook(await startApp(workspace), {
    createOrder: async (request) => {
      const [customerId, id] = [randomUUID(), randomUUID()];
      accepted(await request("PUT", `/customers/${customerId}`, { email: "a@b.example", creditLimitCents: 100000 }), "create customer");
      const lines = [{ productId: randomUUID(), unitPriceCents: 500, quantity: 2 }];
      accepted(await request("PUT", `/orders/${id}`, { customerId, lines, currency: "EUR" }), "create order");
      return id;
    },
    readOrder: async (request, id) => (await request("GET", `/orders/${id}`)).body,
  });
});
