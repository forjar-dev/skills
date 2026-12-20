import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { RestockAlertRequester } from "../../../../../../src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js";
import { InvalidRestockAlertEmailError } from "../../../../../../src/contexts/catalog/restock-alerts/domain/RestockAlertEmail.js";
import { RestockAlertMother } from "../../domain/RestockAlertMother.js";
import { MockRestockAlertRepository } from "../../domain/MockRestockAlertRepository.js";
import { MockRestockAlertCatalog } from "../../domain/MockRestockAlertCatalog.js";
import { MockEventBus } from "../../../../shared/domain/MockEventBus.js";

describe("RestockAlertRequester should", () => {
  it("request an alert for an existing product", async () => {
    const alerts = new MockRestockAlertRepository();
    const catalog = new MockRestockAlertCatalog();
    const eventBus = new MockEventBus();
    const alert = RestockAlertMother.create();
    const { productId, email } = alert.toPrimitives();
    catalog.shouldHave(productId);

    await new RestockAlertRequester(alerts, catalog, eventBus).requestAlert(productId, email);

    assert.equal(alerts.saved.length, 1);
    assert.equal(eventBus.published.length, 1);
  });

  it("fail when the email is not valid", async () => {
    const alerts = new MockRestockAlertRepository();
    const catalog = new MockRestockAlertCatalog();
    const eventBus = new MockEventBus();
    const { productId } = RestockAlertMother.create().toPrimitives();
    catalog.shouldHave(productId);

    await assert.rejects(
      new RestockAlertRequester(alerts, catalog, eventBus).requestAlert(productId, "not-an-email"),
      InvalidRestockAlertEmailError,
    );
    alerts.assertNothingSaved();
    eventBus.assertNothingPublished();
  });
});
