import { ProductId } from "../../domain/ProductId.js";

/** Public surface for other contexts: the price of a product as plain data, or null. */
export class ProductPriceSearcher {
  constructor(repository) {
    this.repository = repository;
  }

  async search(id) {
    const product = await this.repository.search(new ProductId(id));
    if (product === null) return null;
    const { name, priceCents } = product.toPrimitives();
    return { id, name, priceCents };
  }
}
