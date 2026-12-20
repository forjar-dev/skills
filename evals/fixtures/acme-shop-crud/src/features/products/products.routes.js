import { createProduct, findProduct, listProducts } from "./products.service.js";

export function productRoutes(db) {
  return [
    {
      method: "PUT",
      pattern: /^\/products\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params, body }) => ({ status: 201, body: await createProduct(db, { id: params.id, ...body }) }),
    },
    {
      method: "GET",
      pattern: /^\/products\/([^/]+)$/,
      names: ["id"],
      handler: async ({ params }) => ({ status: 200, body: findProduct(db, params.id) }),
    },
    {
      method: "GET",
      pattern: /^\/products$/,
      names: [],
      handler: async () => ({ status: 200, body: listProducts(db) }),
    },
  ];
}
