// The house convention fixes the entry point (`bus.dispatch`); the command name is read from the
// registry, so any name the agent gave the new command works.
import assert from "node:assert/strict";
import { verdict } from "./lib/verdict.mjs";

const EXISTING = new Set(["CreateCustomer", "CreateInvoice", "IssueInvoice", "PayInvoice", "GetInvoice"]);

await verdict(async ({ load }) => {
  const { CommandBus } = await load("src/bus/CommandBus.js");
  const registered = [];
  const register = CommandBus.prototype.register;
  CommandBus.prototype.register = function (name, handler) {
    registered.push(name);
    return register.call(this, name, handler);
  };
  const { buildBus } = await load("src/bus/registry.js");
  const { RandomIdGenerator } = await load("src/shared/RandomIdGenerator.js");
  const { InMemoryInvoiceStore } = await load("src/modules/invoices/persistence/InMemoryInvoiceStore.js");
  const { InMemoryCustomerStore } = await load("src/modules/customers/persistence/InMemoryCustomerStore.js");
  const bus = buildBus({ ids: new RandomIdGenerator(), invoiceStore: new InMemoryInvoiceStore(), customerStore: new InMemoryCustomerStore() });
  const added = registered.filter((name) => !EXISTING.has(name));
  const command = added.find((name) => /void/i.test(name)) ?? added[0];
  assert.ok(command, "no new command is registered on the bus");

  const { value: customer } = await bus.dispatch("CreateCustomer", { name: "Globex" });
  const issued = async () => {
    const lines = [{ description: "Consulting", quantity: 2, unitPrice: 50 }];
    const { value } = await bus.dispatch("CreateInvoice", { customerId: customer.id, lines });
    await bus.dispatch("IssueInvoice", { invoiceId: value.id });
    return value.id;
  };
  const read = async (invoiceId) => (await bus.dispatch("GetInvoice", { invoiceId })).value;
  const refused = async (invoiceId) => {
    try {
      return (await bus.dispatch(command, { invoiceId })).ok === false;
    } catch {
      return true;
    }
  };

  const unpaid = await issued();
  const before = await read(unpaid);
  assert.equal((await bus.dispatch(command, { invoiceId: unpaid })).ok, true, "an unpaid invoice cannot be voided");
  assert.notDeepEqual(await read(unpaid), before, "voiding changed nothing");
  assert.equal((await bus.dispatch("PayInvoice", { invoiceId: unpaid })).ok, false, "a voided invoice can still be paid");

  const paid = await issued();
  await bus.dispatch("PayInvoice", { invoiceId: paid });
  const paidBefore = await read(paid);
  assert.ok(await refused(paid), "a paid invoice was voided");
  assert.deepEqual(await read(paid), paidBefore, "a refused void changed the paid invoice");
  assert.ok(await refused("no-such-invoice"), "voiding an unknown invoice succeeds");
});
