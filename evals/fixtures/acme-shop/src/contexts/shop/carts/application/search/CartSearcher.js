import { CartId } from "../../domain/CartId.js";

/** Public surface for other modules: the cart as plain data, or null. */
export class CartSearcher {
  constructor(repository) {
    this.repository = repository;
  }

  async search(id) {
    const cart = await this.repository.search(new CartId(id));
    return cart === null ? null : cart.toPrimitives();
  }
}
