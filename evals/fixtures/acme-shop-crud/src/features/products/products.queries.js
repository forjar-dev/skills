export function insertProduct(db, product) {
  db.products.set(product.id, structuredClone(product));
  return product;
}

export function selectProductById(db, id) {
  const row = db.products.get(id);
  return row === undefined ? null : structuredClone(row);
}

export function selectAllProducts(db) {
  return [...db.products.values()].map((row) => structuredClone(row));
}
