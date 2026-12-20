import { DomainError } from "../../../shared/domain/DomainError.js";

export class RestockAlertProductDoesNotExistError extends DomainError {
  constructor(id) {
    super(`The product <${id}> does not exist`);
    this.id = id;
  }
}
