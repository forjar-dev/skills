import { RestockAlert } from "../../domain/RestockAlert.js";
import { RestockAlertProductDoesNotExistError } from "../../domain/RestockAlertProductDoesNotExistError.js";
import { RestockAlertProductId } from "../../domain/RestockAlertProductId.js";

export class RestockAlertRequester {
  constructor(repository, catalog, eventBus) {
    this.repository = repository;
    this.catalog = catalog;
    this.eventBus = eventBus;
  }

  async request(alertId, productId, email) {
    const alert = RestockAlert.request(alertId, productId, email);
    if (!(await this.catalog.exists(new RestockAlertProductId(productId)))) throw new RestockAlertProductDoesNotExistError(productId);
    await this.repository.save(alert);
    await this.eventBus.publish(alert.pullDomainEvents());
  }
}
