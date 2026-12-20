import { validateProductInput } from "./products.schema.js";
import { insertProduct, selectAllProducts, selectProductById } from "./products.queries.js";

export class ProductDoesNotExistError extends Error {
  constructor(id) {
    super(`Product <${id}> does not exist`);
    this.name = "ProductDoesNotExistError";
    this.productId = id;
  }
}

export class ProductAlreadyExistsError extends Error {
  constructor(id) {
    super(`Product <${id}> already exists`);
    this.name = "ProductAlreadyExistsError";
    this.productId = id;
  }
}

export async function createProduct(db, rawInput) {
  const product = validateProductInput(rawInput);
  return db.transaction(async (tx) => {
    const existing = selectProductById(tx, product.id);
    if (existing !== null) {
      if (existing.name === product.name && existing.priceCents === product.priceCents && existing.currency === product.currency) {
        return existing;
      }
      throw new ProductAlreadyExistsError(product.id);
    }
    return insertProduct(tx, product);
  });
}

export function findProduct(db, id) {
  const product = selectProductById(db, id);
  if (product === null) throw new ProductDoesNotExistError(id);
  return product;
}

export function listProducts(db) {
  return selectAllProducts(db);
}
