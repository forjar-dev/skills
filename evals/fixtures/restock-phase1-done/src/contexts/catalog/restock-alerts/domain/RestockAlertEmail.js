import { DomainError } from "../../../shared/domain/DomainError.js";

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export class InvalidRestockAlertEmailError extends DomainError {
  constructor(value) {
    super(`<${value}> is not a valid email`);
    this.value = value;
  }
}

export class RestockAlertEmail {
  constructor(value) {
    if (typeof value !== "string" || !EMAIL.test(value)) throw new InvalidRestockAlertEmailError(value);
    this.value = value;
  }
}
