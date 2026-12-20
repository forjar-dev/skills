export function saveOrder(db, order) {
  db.orders.set(order.id, structuredClone(order));
  return order;
}

export function searchOrderRow(db, id) {
  const row = db.orders.get(id);
  return row === undefined ? null : structuredClone(row);
}

export function listOrderRows(db) {
  return [...db.orders.values()].map((row) => structuredClone(row));
}
