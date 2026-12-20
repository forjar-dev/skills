export class MockRestockAlertCatalog {
  constructor() {
    this.productIds = new Set();
  }

  shouldHave(productId) {
    this.productIds.add(productId);
  }

  async exists(id) {
    return this.productIds.has(id.value);
  }
}
