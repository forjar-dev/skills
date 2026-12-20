import { createDb } from "../shared/db.js";
import { createCatalogModule } from "../modules/catalog/index.js";
import { createOrdersModule } from "../modules/orders/index.js";

export function buildContainer() {
  const db = createDb();
  const catalog = createCatalogModule(db);
  const orders = createOrdersModule({
    db,
    catalog: { searchProduct: (id) => catalog.searchProduct(id) },
  });
  return { db, catalog, orders };
}
