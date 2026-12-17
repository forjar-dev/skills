import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { CompanySearcher } from "../../../../../../src/contexts/contacts/companies/application/search/CompanySearcher.js";
import { CompanyMother } from "../../domain/CompanyMother.js";
import { MockCompanyRepository } from "../../domain/MockCompanyRepository.js";
import { UuidMother } from "../../../../shared/domain/UuidMother.js";

describe("CompanySearcher should", () => {
  it("answer an existing company as plain data", async () => {
    const repository = new MockCompanyRepository();
    const company = CompanyMother.create();
    repository.shouldSearch(company);

    const found = await new CompanySearcher(repository).search(company.id.value);

    assert.deepEqual(found, company.toPrimitives());
  });

  it("answer null when the company does not exist", async () => {
    const repository = new MockCompanyRepository();
    repository.shouldSearchAndReturnNull();

    assert.equal(await new CompanySearcher(repository).search(UuidMother.create()), null);
  });
});
