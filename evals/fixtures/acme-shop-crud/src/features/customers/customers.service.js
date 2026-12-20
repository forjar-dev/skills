import { validateCustomerInput } from "./customers.schema.js";
import { insertCustomer, selectCustomerById } from "./customers.queries.js";

export class CustomerDoesNotExistError extends Error {
  constructor(id) {
    super(`Customer <${id}> does not exist`);
    this.name = "CustomerDoesNotExistError";
    this.customerId = id;
  }
}

export class CustomerAlreadyExistsError extends Error {
  constructor(id) {
    super(`Customer <${id}> already exists`);
    this.name = "CustomerAlreadyExistsError";
    this.customerId = id;
  }
}

export async function createCustomer(db, rawInput) {
  const customer = validateCustomerInput(rawInput);
  return db.transaction(async (tx) => {
    const existing = selectCustomerById(tx, customer.id);
    if (existing !== null) {
      if (existing.email === customer.email && existing.creditLimitCents === customer.creditLimitCents) {
        return existing;
      }
      throw new CustomerAlreadyExistsError(customer.id);
    }
    return insertCustomer(tx, customer);
  });
}

export function findCustomer(db, id) {
  const customer = selectCustomerById(db, id);
  if (customer === null) throw new CustomerDoesNotExistError(id);
  return customer;
}
