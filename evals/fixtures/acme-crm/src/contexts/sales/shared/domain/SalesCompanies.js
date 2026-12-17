/**
 * Port owned by the sales context. Wired in the composition root to CompanySearcher (contacts).
 *
 * search(id: SalesCompanyId): Promise<SalesCompany | null>
 */
export class SalesCompanies {
  async search(_id) { throw new Error("not implemented"); }
}
