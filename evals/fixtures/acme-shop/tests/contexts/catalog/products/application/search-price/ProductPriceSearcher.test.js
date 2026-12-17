import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { ProductPriceSearcher } from "../../../../../../src/contexts/catalog/products/application/search-price/ProductPriceSearcher.js";
import { ProductMother } from "../../domain/ProductMother.js";
import { MockProductRepository } from "../../domain/MockProductRepository.js";
import { UuidMother } from "../../../../shared/domain/UuidMother.js";

describe("ProductPriceSearcher should", () => {
  it("answer the name and price of an existing product as plain data", async () => {
    const repository = new MockProductRepository();
    const product = ProductMother.create();
    repository.shouldSearch(product);

    const found = await new ProductPriceSearcher(repository).search(product.id.value);

    assert.deepEqual(found, {
      id: product.id.value,
      name: product.name.value,
      priceCents: product.price.cents,
    });
  });

  it("answer null when the product does not exist", async () => {
    const repository = new MockProductRepository();
    repository.shouldSearchAndReturnNull();

    assert.equal(await new ProductPriceSearcher(repository).search(UuidMother.create()), null);
  });
});
