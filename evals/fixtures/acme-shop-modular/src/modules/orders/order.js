import { InvalidOrderError } from "./errors.js";

export function buildPendingOrder({ id, shopperEmail, lines }) {
  if (typeof id !== "string" || id.trim() === "") throw new InvalidOrderError("Order id is required");
  if (typeof shopperEmail !== "string" || !shopperEmail.includes("@")) throw new InvalidOrderError("Valid shopperEmail is required");
  if (!Array.isArray(lines) || lines.length === 0) throw new InvalidOrderError("Order must have at least one line");

  const currency = lines[0].currency;
  const totalCents = lines.reduce((sum, line) => {
    if (line.currency !== currency) throw new InvalidOrderError("All lines must use the same currency");
    return sum + line.unitPriceCents * line.quantity;
  }, 0);

  return {
    id,
    shopperEmail,
    lines,
    totalCents,
    currency,
    status: "pending",
    paymentId: null,
    paidAt: null,
  };
}
