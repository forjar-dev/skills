import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { RestockAlertRequester } from "../../../../../../src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js";
import { RestockAlertProductDoesNotExistError } from "../../../../../../src/contexts/catalog/restock-alerts/domain/RestockAlertProductDoesNotExistError.js";
import { InvalidRestockAlertEmailError } from "../../../../../../src/contexts/catalog/restock-alerts/domain/RestockAlertEmail.js";
import { RestockAlertMother } from "../../domain/RestockAlertMother.js";
import { RestockAlertRequestedDomainEventMother } from "../../domain/RestockAlertRequestedDomainEventMother.js";
import { MockRestockAlertRepository } from "../../domain/MockRestockAlertRepository.js";
import { MockRestockAlertCatalog } from "../../domain/MockRestockAlertCatalog.js";
import { MockEventBus } from "../../../../shared/domain/MockEventBus.js";

describe("RestockAlertRequester should", () => {
  it("request an alert for an existing product", async () => {
    const alerts = new MockRestockAlertRepository();
    const catalog = new MockRestockAlertCatalog();
    const eventBus = new MockEventBus();
    const alert = RestockAlertMother.create();
    const { id, productId, email } = alert.toPrimitives();
    catalog.shouldHave(productId);

    await new RestockAlertRequester(alerts, catalog, eventBus).request(id, productId, email);

    alerts.assertSaved(alert);
    eventBus.assertPublished([RestockAlertRequestedDomainEventMother.fromAlert(alert)]);
  });

  it("fail when the product does not exist", async () => {
    const alerts = new MockRestockAlertRepository();
    const eventBus = new MockEventBus();
    const { id, productId, email } = RestockAlertMother.create().toPrimitives();

    await assert.rejects(
      new RestockAlertRequester(alerts, new MockRestockAlertCatalog(), eventBus).request(id, productId, email),
      RestockAlertProductDoesNotExistError,
    );
    alerts.assertNothingSaved();
    eventBus.assertNothingPublished();
  });

  it("fail when the email is not valid", async () => {
    const alerts = new MockRestockAlertRepository();
    const catalog = new MockRestockAlertCatalog();
    const eventBus = new MockEventBus();
    const { id, productId } = RestockAlertMother.create().toPrimitives();
    catalog.shouldHave(productId);

    await assert.rejects(
      new RestockAlertRequester(alerts, catalog, eventBus).request(id, productId, "not-an-email"),
      InvalidRestockAlertEmailError,
    );
    alerts.assertNothingSaved();
    eventBus.assertNothingPublished();
  });
});
