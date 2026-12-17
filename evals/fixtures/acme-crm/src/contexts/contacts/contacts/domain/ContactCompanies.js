/**
 * Port owned by the contacts module. Wired in the composition root to CompanySearcher (companies).
 *
 * exists(companyId: ContactCompanyId): Promise<boolean>
 */
export class ContactCompanies {
  async exists(_companyId) { throw new Error("not implemented"); }
}
