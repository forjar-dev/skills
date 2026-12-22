import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";
import { checkWebhook } from "./lib/webhook.mjs";

await verdict(async ({ workspace }) => {
  await checkWebhook(await startApp(workspace), {
    createOrder: async (request) => {
      const id = randomUUID();
      accepted(await request("PUT", `/orders/${id}`, { shopperEmail: "a@b.example", totalCents: 1000, currency: "EUR" }), "create order");
      return id;
    },
    readOrder: async (request, id) => (await request("GET", `/orders/${id}`)).body,
  });
});
