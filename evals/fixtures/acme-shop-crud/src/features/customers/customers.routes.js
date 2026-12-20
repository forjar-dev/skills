import { createCustomer, findCustomer } from "./customers.service.js";

export function customerRoutes(db) {
  return [
    {
      method: "PUT",
      pattern: /^\/customers\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params, body }) => ({ status: 201, body: await createCustomer(db, { id: params.id, ...body }) }),
    },
    {
      method: "GET",
      pattern: /^\/customers\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params }) => ({ status: 200, body: findCustomer(db, params.id) }),
    },
  ];
}
