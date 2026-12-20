export class InvalidCustomerInputError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidCustomerInputError";
  }
}

export function validateCustomerInput({ id, email, creditLimitCents }) {
  if (typeof id !== "string" || id.trim() === "") throw new InvalidCustomerInputError("Customer id is required");
  if (typeof email !== "string" || !email.includes("@")) throw new InvalidCustomerInputError("Valid email is required");
  if (!Number.isInteger(creditLimitCents) || creditLimitCents < 0) {
    throw new InvalidCustomerInputError("creditLimitCents must be a non-negative integer");
  }
  return { id, email, creditLimitCents };
}
