export function saveProduct(db, product) {
  db.products.set(product.id, structuredClone(product));
  return product;
}

export function findProductRow(db, id) {
  const row = db.products.get(id);
  return row === undefined ? null : structuredClone(row);
}

export function listProductRows(db) {
  return [...db.products.values()].map((row) => structuredClone(row));
}
