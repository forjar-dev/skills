import assert from "node:assert/strict";
import { placeOrder, SHOPPER } from "./lib/order-placed.mjs";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ load }) => {
  const event = await placeOrder(load);
  assert.equal(event.customerEmail, SHOPPER, "the event does not carry customerEmail");
  assert.equal(event.shopperEmail, SHOPPER, "consumers that still read shopperEmail break");
});
