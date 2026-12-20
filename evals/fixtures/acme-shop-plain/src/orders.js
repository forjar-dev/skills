export class InvalidOrderError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidOrderError";
  }
}

export class OrderDoesNotExistError extends Error {
  constructor(orderId) {
    super(`Order <${orderId}> does not exist`);
    this.name = "OrderDoesNotExistError";
    this.orderId = orderId;
  }
}

export class OrderAlreadyExistsError extends Error {
  constructor(orderId) {
    super(`Order <${orderId}> already exists`);
    this.name = "OrderAlreadyExistsError";
    this.orderId = orderId;
  }
}

export async function createOrder(store, { id, shopperEmail, totalCents, currency }) {
  if (typeof id !== "string" || id.trim() === "") throw new InvalidOrderError("Order id is required");
  if (typeof shopperEmail !== "string" || !shopperEmail.includes("@")) throw new InvalidOrderError("Valid shopperEmail is required");
  if (!Number.isInteger(totalCents) || totalCents <= 0) throw new InvalidOrderError("totalCents must be a positive integer");
  if (typeof currency !== "string" || currency.length !== 3) throw new InvalidOrderError("currency must be a 3-letter code");

  return store.transaction(async (tx) => {
    const existing = tx.orders.get(id);
    if (existing !== undefined) {
      if (existing.shopperEmail === shopperEmail && existing.totalCents === totalCents && existing.currency === currency) {
        return existing;
      }
      throw new OrderAlreadyExistsError(id);
    }

    const order = {
      id,
      shopperEmail,
      totalCents,
      currency,
      status: "pending",
      paymentId: null,
      paidAt: null,
    };
    tx.orders.set(id, order);
    return order;
  });
}

export function searchOrder(store, orderId) {
  return store.orders.get(orderId) ?? null;
}

export function findOrder(store, orderId) {
  const order = searchOrder(store, orderId);
  if (order === null) throw new OrderDoesNotExistError(orderId);
  return order;
}

export function listOrders(store) {
  return [...store.orders.values()];
}
