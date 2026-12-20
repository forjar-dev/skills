import {
  CatalogProductDoesNotExistError,
  InvalidOrderError,
  OrderAlreadyExistsError,
  OrderDoesNotExistError,
} from "./errors.js";
import { buildPendingOrder } from "./order.js";
import { listOrderRows, saveOrder, searchOrderRow } from "./ordersStore.js";

export { CatalogProductDoesNotExistError, InvalidOrderError, OrderAlreadyExistsError, OrderDoesNotExistError };

export function createOrdersModule({ db, catalog }) {
  return {
    async placeOrder({ id, shopperEmail, items }) {
      if (!Array.isArray(items) || items.length === 0) throw new InvalidOrderError("Order requires at least one item");

      const lines = [];
      for (const item of items) {
        if (!Number.isInteger(item?.quantity) || item.quantity <= 0) {
          throw new InvalidOrderError("Item quantity must be a positive integer");
        }
        const product = await catalog.searchProduct(item.productId);
        if (product === null) throw new CatalogProductDoesNotExistError(item.productId);
        lines.push({
          productId: product.id,
          name: product.name,
          unitPriceCents: product.priceCents,
          currency: product.currency,
          quantity: item.quantity,
        });
      }

      const order = buildPendingOrder({ id, shopperEmail, lines });
      return db.transaction(async (tx) => {
        const existing = searchOrderRow(tx, order.id);
        if (existing !== null) {
          if (existing.shopperEmail === order.shopperEmail && existing.totalCents === order.totalCents) return existing;
          throw new OrderAlreadyExistsError(order.id);
        }
        return saveOrder(tx, order);
      });
    },
    findOrder(id) {
      const order = searchOrderRow(db, id);
      if (order === null) throw new OrderDoesNotExistError(id);
      return order;
    },
    listOrders() {
      return listOrderRows(db);
    },
  };
}
