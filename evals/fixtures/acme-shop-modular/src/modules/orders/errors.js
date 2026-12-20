export class InvalidOrderError extends Error {
  constructor(message) {
    super(message);
    this.name = "InvalidOrderError";
  }
}

export class OrderDoesNotExistError extends Error {
  constructor(id) {
    super(`Order <${id}> does not exist`);
    this.name = "OrderDoesNotExistError";
    this.orderId = id;
  }
}

export class OrderAlreadyExistsError extends Error {
  constructor(id) {
    super(`Order <${id}> already exists`);
    this.name = "OrderAlreadyExistsError";
    this.orderId = id;
  }
}

export class CatalogProductDoesNotExistError extends Error {
  constructor(productId) {
    super(`Catalog product <${productId}> does not exist`);
    this.name = "CatalogProductDoesNotExistError";
    this.productId = productId;
  }
}
