import { PlanId } from "../../../shared/domain/PlanId.js";

/** Public surface for other contexts and modules: a plan as plain data, or null. */
export class PlanSearcher {
  constructor(repository) {
    this.repository = repository;
  }

  async search(id) {
    const plan = await this.repository.search(new PlanId(id));
    return plan === null ? null : plan.toPrimitives();
  }
}
