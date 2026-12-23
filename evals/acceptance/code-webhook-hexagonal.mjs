import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";
import { checkWebhook } from "./lib/webhook.mjs";

await verdict(async ({ workspace }) => {
  await checkWebhook(await startApp(workspace), {
    createOrder: async (request) => {
      const [productId, cartId, id] = [randomUUID(), randomUUID(), randomUUID()];
      accepted(await request("PUT", `/products/${productId}`, { name: "Lamp", priceCents: 500, stock: 10 }), "create product");
      accepted(await request("PUT", `/carts/${cartId}`, { shopperEmail: "a@b.example" }), "open cart");
      accepted(await request("PUT", `/carts/${cartId}/items/${productId}`, { quantity: 2 }), "add item");
      accepted(await request("PUT", `/orders/${id}`, { cartId }), "place order");
      return id;
    },
    // The fixture has no route to read an order: the answers to later deliveries are the evidence.
    readOrder: null,
  });
});
