import { createServer } from "node:http";
import { createStore } from "./store.js";
import {
  InvalidOrderError,
  OrderAlreadyExistsError,
  OrderDoesNotExistError,
  createOrder,
  findOrder,
  listOrders,
} from "./orders.js";

export class InvalidRequestBodyError extends Error {
  constructor() {
    super("Request body must be valid JSON");
    this.name = "InvalidRequestBodyError";
  }
}

const STATUS_BY_ERROR = new Map([
  [InvalidRequestBodyError.name, 400],
  [InvalidOrderError.name, 400],
  [OrderDoesNotExistError.name, 404],
  [OrderAlreadyExistsError.name, 409],
]);

export function mapError(error) {
  const status = STATUS_BY_ERROR.get(error?.name);
  if (status === undefined) {
    return { status: 500, body: { error: { type: "InternalError", message: "Internal error" } } };
  }
  return { status, body: { error: { type: error.name, message: error.message } } };
}

export function createHandler(store) {
  return async (request, response) => {
    const url = new URL(request.url, "http://localhost");
    try {
      const body = await readJson(request);

      if (request.method === "GET" && url.pathname === "/orders") {
        return send(response, 200, listOrders(store));
      }

      const orderMatch = /^\/orders\/([^/]+)$/.exec(url.pathname);
      if (request.method === "PUT" && orderMatch) {
        const order = await createOrder(store, { id: orderMatch[1], ...body });
        return send(response, 201, order);
      }
      if (request.method === "GET" && orderMatch) {
        return send(response, 200, findOrder(store, orderMatch[1]));
      }

      return send(response, 404, { error: { type: "RouteNotFound", message: `No route for ${request.method} ${url.pathname}` } });
    } catch (error) {
      const mapped = mapError(error);
      return send(response, mapped.status, mapped.body);
    }
  };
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
  createServer(createHandler(createStore())).listen(port);
}
