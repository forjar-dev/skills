import { DealId } from "../../domain/DealId.js";

/** Public surface for other contexts: a deal as plain data, or null. */
export class DealSearcher {
  constructor(repository) {
    this.repository = repository;
  }

  async search(id) {
    const deal = await this.repository.search(new DealId(id));
    return deal === null ? null : deal.toPrimitives();
  }
}
