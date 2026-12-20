export function insertCustomer(db, customer) {
  db.customers.set(customer.id, structuredClone(customer));
  return customer;
}

export function selectCustomerById(db, id) {
  const row = db.customers.get(id);
  return row === undefined ? null : structuredClone(row);
}
