import { InvalidProductError } from "../modules/catalog/index.js";
import {
  CatalogProductDoesNotExistError,
  InvalidOrderError,
  OrderAlreadyExistsError,
  OrderDoesNotExistError,
} from "../modules/orders/index.js";

export class InvalidRequestBodyError extends Error {
  constructor() {
    super("Request body must be valid JSON");
    this.name = "InvalidRequestBodyError";
  }
}

const STATUS_BY_ERROR = new Map([
  [InvalidRequestBodyError.name, 400],
  [InvalidProductError.name, 400],
  [InvalidOrderError.name, 400],
  [OrderDoesNotExistError.name, 404],
  [CatalogProductDoesNotExistError.name, 404],
  [OrderAlreadyExistsError.name, 409],
]);

export function mapError(error) {
  const status = STATUS_BY_ERROR.get(error?.name);
  if (status === undefined) {
    return { status: 500, body: { error: { type: "InternalError", message: "Internal error" } } };
  }
  return { status, body: { error: { type: error.name, message: error.message } } };
}
