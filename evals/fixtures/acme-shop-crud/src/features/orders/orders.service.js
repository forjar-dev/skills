import { findCustomer } from "../customers/customers.service.js";
import { validateOrderInput } from "./orders.schema.js";
import { insertOrder, selectOrderById } from "./orders.queries.js";

export class OrderDoesNotExistError extends Error {
  constructor(id) {
    super(`Order <${id}> does not exist`);
    this.name = "OrderDoesNotExistError";
    this.orderId = id;
  }
}

export class OrderAlreadyExistsError extends Error {
  constructor(id) {
    super(`Order <${id}> already exists`);
    this.name = "OrderAlreadyExistsError";
    this.orderId = id;
  }
}

export async function createOrder(db, rawInput) {
  const input = validateOrderInput(rawInput);
  const totalCents = input.lines.reduce((sum, line) => sum + line.unitPriceCents * line.quantity, 0);

  return db.transaction(async (tx) => {
    const existing = selectOrderById(tx, input.id);
    if (existing !== null) {
      if (existing.customerId === input.customerId && existing.totalCents === totalCents && existing.currency === input.currency) {
        return existing;
      }
      throw new OrderAlreadyExistsError(input.id);
    }

    const customer = findCustomer(tx, input.customerId);
    const order = {
      id: input.id,
      customerId: customer.id,
      shopperEmail: customer.email,
      lines: input.lines,
      totalCents,
      currency: input.currency,
      status: "pending",
      paymentId: null,
      paidAt: null,
    };
    return insertOrder(tx, order);
  });
}

export function findOrder(db, id) {
  const order = selectOrderById(db, id);
  if (order === null) throw new OrderDoesNotExistError(id);
  return order;
}
