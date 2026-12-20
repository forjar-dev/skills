import { createServer } from "node:http";
import { createDb } from "./db.js";
import { productRoutes } from "./features/products/products.routes.js";
import { customerRoutes } from "./features/customers/customers.routes.js";
import { orderRoutes } from "./features/orders/orders.routes.js";
import { InvalidProductInputError } from "./features/products/products.schema.js";
import { ProductAlreadyExistsError, ProductDoesNotExistError } from "./features/products/products.service.js";
import { InvalidCustomerInputError } from "./features/customers/customers.schema.js";
import { CustomerAlreadyExistsError, CustomerDoesNotExistError } from "./features/customers/customers.service.js";
import { InvalidOrderInputError } from "./features/orders/orders.schema.js";
import { OrderAlreadyExistsError, OrderDoesNotExistError } from "./features/orders/orders.service.js";

export class InvalidRequestBodyError extends Error {
  constructor() {
    super("Request body must be valid JSON");
    this.name = "InvalidRequestBodyError";
  }
}

const STATUS_BY_ERROR = new Map([
  [InvalidRequestBodyError.name, 400],
  [InvalidProductInputError.name, 400],
  [InvalidCustomerInputError.name, 400],
  [InvalidOrderInputError.name, 400],
  [ProductDoesNotExistError.name, 404],
  [CustomerDoesNotExistError.name, 404],
  [OrderDoesNotExistError.name, 404],
  [ProductAlreadyExistsError.name, 409],
  [CustomerAlreadyExistsError.name, 409],
  [OrderAlreadyExistsError.name, 409],
]);

export function mapError(error) {
  const status = STATUS_BY_ERROR.get(error?.name);
  if (status === undefined) {
    return { status: 500, body: { error: { type: "InternalError", message: "Internal error" } } };
  }
  return { status, body: { error: { type: error.name, message: error.message } } };
}

export function createAppHandler(db) {
  const routes = [...productRoutes(db), ...customerRoutes(db), ...orderRoutes(db)];

  return async (request, response) => {
    const url = new URL(request.url, "http://localhost");
    const matched = routes
      .filter((route) => route.method === request.method)
      .map((route) => ({ route, match: route.pattern.exec(url.pathname) }))
      .find(({ match }) => match !== null);

    if (matched === undefined) {
      return send(response, 404, { error: { type: "RouteNotFound", message: `No route for ${request.method} ${url.pathname}` } });
    }

    try {
      const params = Object.fromEntries(matched.route.names.map((name, i) => [name, matched.match[i + 1]]));
      const body = await readJson(request);
      const result = await matched.route.handler({ params, body, query: url.searchParams });
      return send(response, result.status, result.body);
    } catch (error) {
      const mapped = mapError(error);
      return send(response, mapped.status, mapped.body);
    }
  };
}

export function createAppServer(db) {
  return createServer(createAppHandler(db));
}

async function readJson(request) {
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  const text = Buffer.concat(chunks).toString("utf8");
  if (text === "") return {};
  try {
    return JSON.parse(text);
  } catch {
    throw new InvalidRequestBodyError();
  }
}

function send(response, status, body) {
  if (body === undefined) {
    response.writeHead(status).end();
    return;
  }
  response.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const port = Number(process.env.PORT ?? 3000);
  createAppServer(createDb()).listen(port);
}
