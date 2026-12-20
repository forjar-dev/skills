export function buildRoutes(container) {
  return [
    {
      method: "PUT",
      pattern: /^\/products\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params, body }) => ({ status: 201, body: await container.catalog.createProduct({ id: params.id, ...body }) }),
    },
    {
      method: "GET",
      pattern: /^\/products$/,
      names: [],
      handler: async () => ({ status: 200, body: container.catalog.listProducts() }),
    },
    {
      method: "PUT",
      pattern: /^\/orders\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params, body }) => ({ status: 201, body: await container.orders.placeOrder({ id: params.id, ...body }) }),
    },
    {
      method: "GET",
      pattern: /^\/orders\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params }) => ({ status: 200, body: container.orders.findOrder(params.id) }),
    },
  ];
}
