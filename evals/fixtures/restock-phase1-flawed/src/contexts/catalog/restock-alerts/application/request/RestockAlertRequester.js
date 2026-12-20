import { randomUUID } from "node:crypto";
import { RestockAlert } from "../../domain/RestockAlert.js";
import { RestockAlertProductDoesNotExistError } from "../../domain/RestockAlertProductDoesNotExistError.js";
import { RestockAlertProductId } from "../../domain/RestockAlertProductId.js";

export class RestockAlertRequester {
  constructor(repository, catalog, eventBus) {
    this.repository = repository;
    this.catalog = catalog;
    this.eventBus = eventBus;
  }

  async requestAlert(productId, email) {
    const alert = RestockAlert.request(randomUUID(), productId, email);
    if (!(await this.catalog.exists(new RestockAlertProductId(productId)))) throw new RestockAlertProductDoesNotExistError(productId);
    await this.repository.save(alert);
    await this.eventBus.publish(alert.pullDomainEvents());
  }

  async cancel(alert) {
    alert.cancel();
    await this.repository.save(alert);
  }
}
