import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { PlanSearcher } from "../../../../../../src/contexts/plans/plans/application/search-one/PlanSearcher.js";
import { PlanMother } from "../../domain/PlanMother.js";
import { MockPlanRepository } from "../../domain/MockPlanRepository.js";
import { UuidMother } from "../../../../shared/domain/UuidMother.js";

describe("PlanSearcher should", () => {
  it("answer an existing plan as plain data", async () => {
    const repository = new MockPlanRepository();
    const plan = PlanMother.create();
    repository.shouldSearch(plan);

    const found = await new PlanSearcher(repository).search(plan.id.value);

    assert.deepEqual(found, plan.toPrimitives());
  });

  it("answer null when the plan does not exist", async () => {
    const repository = new MockPlanRepository();
    repository.shouldSearchAndReturnNull();

    assert.equal(await new PlanSearcher(repository).search(UuidMother.create()), null);
  });
});
