export class InvalidProductInputError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidProductInputError";
  }
}

export function validateProductInput({ id, name, priceCents, currency }) {
  if (typeof id !== "string" || id.trim() === "") throw new InvalidProductInputError("Product id is required");
  if (typeof name !== "string" || name.trim() === "") throw new InvalidProductInputError("Product name is required");
  if (!Number.isInteger(priceCents) || priceCents <= 0) throw new InvalidProductInputError("priceCents must be a positive integer");
  if (typeof currency !== "string" || currency.length !== 3) throw new InvalidProductInputError("currency must be a 3-letter code");
  return { id, name: name.trim(), priceCents, currency };
}
