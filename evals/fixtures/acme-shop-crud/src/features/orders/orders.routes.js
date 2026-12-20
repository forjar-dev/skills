import { createOrder, findOrder } from "./orders.service.js";

export function orderRoutes(db) {
  return [
    {
      method: "PUT",
      pattern: /^\/orders\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params, body }) => ({ status: 201, body: await createOrder(db, { id: params.id, ...body }) }),
    },
    {
      method: "GET",
      pattern: /^\/orders\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params }) => ({ status: 200, body: findOrder(db, params.id) }),
    },
  ];
}
