import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { CartSearcher } from "../../../../../../src/contexts/shop/carts/application/search/CartSearcher.js";
import { CartMother } from "../../domain/CartMother.js";
import { MockCartRepository } from "../../domain/MockCartRepository.js";
import { UuidMother } from "../../../../shared/domain/UuidMother.js";

describe("CartSearcher should", () => {
  it("answer an existing cart as plain data", async () => {
    const repository = new MockCartRepository();
    const cart = CartMother.withItem(UuidMother.create(), 2);
    repository.shouldSearch(cart);

    const found = await new CartSearcher(repository).search(cart.id.value);

    assert.deepEqual(found, cart.toPrimitives());
  });

  it("answer null when the cart does not exist", async () => {
    const repository = new MockCartRepository();
    repository.shouldSearchAndReturnNull();

    assert.equal(await new CartSearcher(repository).search(UuidMother.create()), null);
  });
});
