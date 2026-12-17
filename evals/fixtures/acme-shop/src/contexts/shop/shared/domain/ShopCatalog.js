/**
 * Port owned by the shop context. Wired in the composition root to ProductPriceSearcher (catalog).
 *
 * search(id: CatalogItemId): Promise<CatalogItem | null>
 */
export class ShopCatalog {
  async search(_id) { throw new Error("not implemented"); }
}
