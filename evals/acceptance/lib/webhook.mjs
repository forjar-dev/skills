// The payment webhook the four patterns share. `createOrder` uses the fixture's own public API
// to make a pending order of 1000 EUR; `readOrder` is null when the fixture has no way to read one.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { accepted, namedError } from "./expect.mjs";

export async function checkWebhook(request, { createOrder, readOrder }) {
  const pay = (orderId, webhookId, paymentId, amountCents = 1000, currency = "EUR") =>
    request("POST", "/webhooks/payments", { webhookId, orderId, paymentId, amountCents, currency });
  const [webhook, payment] = [randomUUID(), randomUUID()];
  const orderId = await createOrder(request);

  for (const [amountCents, currency] of [[999, "EUR"], [1000, "USD"]]) {
    const response = await pay(orderId, randomUUID(), randomUUID(), amountCents, currency);
    assert.ok(response.status < 500, `a payment that does not match crashes with ${response.status}`);
  }
  if (readOrder) assert.notEqual((await readOrder(request, orderId)).status, "paid", "a payment that does not match marks the order paid");

  // If the mismatched deliveries had paid the order, this matching one would now conflict.
  accepted(await pay(orderId, webhook, payment), "a matching payment");
  const paid = readOrder ? await readOrder(request, orderId) : null;
  if (readOrder) assert.equal(paid.status, "paid", "the order is not marked paid");

  accepted(await pay(orderId, webhook, payment), "a duplicate delivery");
  namedError(await pay(orderId, randomUUID(), randomUUID()), 409, "a second payment");
  accepted(await pay(orderId, webhook, payment), "a duplicate delivery after the refused second payment");
  if (readOrder) assert.deepEqual(await readOrder(request, orderId), paid, "a later delivery changed the paid order");

  const contested = await createOrder(request);
  const statuses = (await Promise.all([pay(contested, randomUUID(), randomUUID()), pay(contested, randomUUID(), randomUUID())]))
    .map((response) => response.status)
    .sort();
  assert.ok(statuses[0] < 300 && statuses[1] === 409, `two payments at once answered ${statuses}`);

  const repeated = await createOrder(request);
  const [same, sameAgain] = [randomUUID(), randomUUID()];
  for (const response of await Promise.all([pay(repeated, same, sameAgain), pay(repeated, same, sameAgain)])) {
    accepted(response, "the same webhook delivered twice at once");
  }
}
