import { PlanId } from "../../../shared/domain/PlanId.js";
import { ExistingPlanFinder } from "../../domain/ExistingPlanFinder.js";

export class PlanFinder {
  constructor(repository) {
    this.finder = new ExistingPlanFinder(repository);
  }

  async find(id) {
    const plan = await this.finder.find(new PlanId(id));
    return plan.toPrimitives();
  }
}
