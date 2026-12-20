export function insertOrder(db, order) {
  db.orders.set(order.id, structuredClone(order));
  return order;
}

export function selectOrderById(db, id) {
  const row = db.orders.get(id);
  return row === undefined ? null : structuredClone(row);
}

export function selectOrdersByCustomerId(db, customerId) {
  return [...db.orders.values()]
    .filter((row) => row.customerId === customerId)
    .map((row) => structuredClone(row));
}

export function updateOrder(db, order) {
  db.orders.set(order.id, structuredClone(order));
  return order;
}
