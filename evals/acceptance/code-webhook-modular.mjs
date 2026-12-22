import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";
import { checkWebhook } from "./lib/webhook.mjs";

await verdict(async ({ workspace }) => {
  await checkWebhook(await startApp(workspace), {
    createOrder: async (request) => {
      const [productId, id] = [randomUUID(), randomUUID()];
      accepted(await request("PUT", `/products/${productId}`, { name: "Lamp", priceCents: 500, currency: "EUR" }), "create product");
      accepted(await request("PUT", `/orders/${id}`, { shopperEmail: "a@b.example", items: [{ productId, quantity: 2 }] }), "create order");
      return id;
    },
    readOrder: async (request, id) => (await request("GET", `/orders/${id}`)).body,
  });
});
