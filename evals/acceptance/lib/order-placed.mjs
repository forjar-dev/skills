// Places an order in the acme-shop fixture through its composition root and records what reaches
// the event bus and the email sender.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";

export const SHOPPER = "shopper@example.com";

export async function placeOrder(load) {
  const { InMemoryEventBus } = await load("src/contexts/shared/infrastructure/InMemoryEventBus.js");
  const published = [];
  const publish = InMemoryEventBus.prototype.publish;
  InMemoryEventBus.prototype.publish = function (events) {
    published.push(...events);
    return publish.call(this, events);
  };

  const container = (await load("src/apps/api/container.js")).buildContainer();
  const [productId, cartId] = [randomUUID(), randomUUID()];
  await container.productCreator.create(productId, "Blue mug", 800, 10);
  await container.cartOpener.open(cartId, SHOPPER);
  await container.cartItemAdder.add(cartId, productId, 2);
  await container.orderPlacer.place(randomUUID(), cartId);

  const placed = published.filter((event) => event.eventName === "acme.shop.order.placed");
  assert.equal(placed.length, 1, "placing an order does not publish one acme.shop.order.placed");
  assert.deepEqual(container.emailSender.sent.map((email) => email.to), [SHOPPER], "the confirmation does not reach the shopper");
  return placed[0].toPrimitives();
}
