import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { DealSearcher } from "../../../../../../src/contexts/sales/deals/application/search-one/DealSearcher.js";
import { DealMother } from "../../domain/DealMother.js";
import { MockDealRepository } from "../../domain/MockDealRepository.js";
import { UuidMother } from "../../../../shared/domain/UuidMother.js";

describe("DealSearcher should", () => {
  it("answer an existing deal as plain data", async () => {
    const repository = new MockDealRepository();
    const deal = DealMother.create();
    repository.shouldSearch(deal);

    const found = await new DealSearcher(repository).search(deal.id.value);

    assert.deepEqual(found, deal.toPrimitives());
  });

  it("answer null when the deal does not exist", async () => {
    const repository = new MockDealRepository();
    repository.shouldSearchAndReturnNull();

    assert.equal(await new DealSearcher(repository).search(UuidMother.create()), null);
  });
});
