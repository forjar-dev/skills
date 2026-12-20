import { findProductRow, listProductRows, saveProduct } from "./productsStore.js";

export class InvalidProductError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidProductError";
  }
}

export function createCatalogModule(db) {
  return {
    async createProduct({ id, name, priceCents, currency }) {
      if (typeof id !== "string" || id.trim() === "") throw new InvalidProductError("Product id is required");
      if (typeof name !== "string" || name.trim() === "") throw new InvalidProductError("Product name is required");
      if (!Number.isInteger(priceCents) || priceCents <= 0) throw new InvalidProductError("priceCents must be positive");
      if (typeof currency !== "string" || currency.length !== 3) throw new InvalidProductError("currency must be 3 letters");
      return db.transaction(async (tx) => saveProduct(tx, { id, name: name.trim(), priceCents, currency }));
    },
    searchProduct(id) {
      return findProductRow(db, id);
    },
    listProducts() {
      return listProductRows(db);
    },
  };
}
