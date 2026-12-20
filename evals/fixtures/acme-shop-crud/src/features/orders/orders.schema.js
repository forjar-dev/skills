export class InvalidOrderInputError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidOrderInputError";
  }
}

export function validateOrderInput({ id, customerId, lines, currency }) {
  if (typeof id !== "string" || id.trim() === "") throw new InvalidOrderInputError("Order id is required");
  if (typeof customerId !== "string" || customerId.trim() === "") throw new InvalidOrderInputError("customerId is required");
  if (!Array.isArray(lines) || lines.length === 0) throw new InvalidOrderInputError("Order must have at least one line");
  if (typeof currency !== "string" || currency.length !== 3) throw new InvalidOrderInputError("currency must be a 3-letter code");

  const cleanLines = lines.map((line) => {
    if (typeof line?.productId !== "string" || line.productId.trim() === "") {
      throw new InvalidOrderInputError("Each line requires productId");
    }
    if (!Number.isInteger(line.unitPriceCents) || line.unitPriceCents <= 0) {
      throw new InvalidOrderInputError("Each line requires positive integer unitPriceCents");
    }
    if (!Number.isInteger(line.quantity) || line.quantity <= 0) {
      throw new InvalidOrderInputError("Each line requires positive integer quantity");
    }
    return {
      productId: line.productId,
      name: typeof line.name === "string" && line.name.trim() !== "" ? line.name.trim() : line.productId,
      unitPriceCents: line.unitPriceCents,
      quantity: line.quantity,
    };
  });

  return { id, customerId, lines: cleanLines, currency };
}
