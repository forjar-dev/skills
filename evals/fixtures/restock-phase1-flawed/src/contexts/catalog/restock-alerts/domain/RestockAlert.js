import { AggregateRoot } from "../../../shared/domain/AggregateRoot.js";
import { RestockAlertEmail } from "./RestockAlertEmail.js";
import { RestockAlertId } from "./RestockAlertId.js";
import { RestockAlertProductId } from "./RestockAlertProductId.js";
import { RestockAlertRequestedDomainEvent } from "./RestockAlertRequestedDomainEvent.js";

export class RestockAlert extends AggregateRoot {
  constructor(id, productId, email) {
    super();
    this.id = id;
    this.productId = productId;
    this.email = email;
    this.cancelled = false;
  }

  static request(id, productId, email) {
    const alert = RestockAlert.fromPrimitives({ id, productId, email });
    alert.record(new RestockAlertRequestedDomainEvent(id, productId, email));
    return alert;
  }

  static fromPrimitives({ id, productId, email }) {
    return new RestockAlert(new RestockAlertId(id), new RestockAlertProductId(productId), new RestockAlertEmail(email));
  }

  cancel() {
    this.cancelled = true;
  }

  toPrimitives() {
    return { id: this.id.value, productId: this.productId.value, email: this.email.value };
  }
}
