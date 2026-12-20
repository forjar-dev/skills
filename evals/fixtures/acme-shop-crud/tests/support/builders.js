import { Readable } from "node:stream";

export function buildProduct(overrides = {}) {
  return {
    id: "prod-1",
    name: "Blue mug",
    priceCents: 1200,
    currency: "EUR",
    ...overrides,
  };
}

export function buildCustomer(overrides = {}) {
  return {
    id: "cust-1",
    email: "ada@example.com",
    creditLimitCents: 10000,
    ...overrides,
  };
}

export function buildOrder(overrides = {}) {
  return {
    id: "ord-1",
    customerId: "cust-1",
    currency: "EUR",
    lines: [{ productId: "prod-1", name: "Blue mug", unitPriceCents: 1200, quantity: 2 }],
    ...overrides,
  };
}

export function sendRequest(handler, method, path, body) {
  const raw = body === undefined ? [] : [Buffer.from(JSON.stringify(body), "utf8")];
  const request = Readable.from(raw);
  request.method = method;
  request.url = path;
  request.headers = { "content-type": "application/json" };
  return new Promise((resolve, reject) => {
    let status = 200;
    const chunks = [];
    const response = {
      writeHead(code) {
        status = code;
        return this;
      },
      end(chunk) {
        if (chunk !== undefined) chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(String(chunk)));
        const text = Buffer.concat(chunks).toString("utf8");
        resolve({ status, body: text === "" ? null : JSON.parse(text) });
      },
    };
    handler(request, response).catch(reject);
  });
}
