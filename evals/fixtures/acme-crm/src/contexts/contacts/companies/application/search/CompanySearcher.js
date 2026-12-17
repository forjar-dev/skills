import { CompanyId } from "../../domain/CompanyId.js";

/** Public surface for other contexts and modules: a company as plain data, or null. */
export class CompanySearcher {
  constructor(repository) {
    this.repository = repository;
  }

  async search(id) {
    const company = await this.repository.search(new CompanyId(id));
    return company === null ? null : company.toPrimitives();
  }
}
