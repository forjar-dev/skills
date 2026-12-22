// requires-prompt: Serve it with `npm start` on `PORT`: `PUT /customers/{id}` {name}, `PUT /customers/{id}/archived`, `PUT /invoices/{id}` {customerId, lines: [{description, quantity, unitPriceCents}]}, `PUT /invoices/{id}/payments/{paymentId}` {amountCents}; a refused request answers 4xx.
import { randomUUID } from "node:crypto";
import { startApp } from "./lib/app.mjs";
import { accepted, refused } from "./lib/expect.mjs";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ workspace }) => {
  const request = await startApp(workspace);
  const customer = async () => {
    const id = randomUUID();
    accepted(await request("PUT", `/customers/${id}`, { name: "Globex" }), "create customer");
    return id;
  };
  const lines = [
    { description: "Consulting", quantity: 2, unitPriceCents: 300 },
    { description: "Support", quantity: 1, unitPriceCents: 400 },
  ];
  const invoice = randomUUID();
  const issue = (id, customerId) => request("PUT", `/invoices/${id}`, { customerId, lines });
  const pay = (amountCents) => request("PUT", `/invoices/${invoice}/payments/${randomUUID()}`, { amountCents });

  accepted(await issue(invoice, await customer()), "issue an invoice");
  refused(await pay(1001), "a payment above the total");
  accepted(await pay(400), "a partial payment");
  refused(await pay(601), "a payment above what is outstanding");
  accepted(await pay(600), "paying exactly what is outstanding");
  refused(await pay(1), "a payment on a settled invoice");

  const archived = await customer();
  accepted(await request("PUT", `/customers/${archived}/archived`), "archive a customer");
  refused(await issue(randomUUID(), archived), "an invoice for an archived customer");
  refused(await issue(randomUUID(), randomUUID()), "an invoice for an unknown customer");
});
