/**
 * In-memory database with atomic serialized transactions (rollback on throw).
 */
export function createDb() {
  const state = {
    products: new Map(),
    customers: new Map(),
    orders: new Map(),
    processedWebhooks: new Map(),
  };

  let queue = Promise.resolve();

  function cloneState(source) {
    return {
      products: new Map([...source.products.entries()].map(([k, v]) => [k, structuredClone(v)])),
      customers: new Map([...source.customers.entries()].map(([k, v]) => [k, structuredClone(v)])),
      orders: new Map([...source.orders.entries()].map(([k, v]) => [k, structuredClone(v)])),
      processedWebhooks: new Map([...source.processedWebhooks.entries()].map(([k, v]) => [k, structuredClone(v)])),
    };
  }

  return {
    get products() {
      return state.products;
    },
    get customers() {
      return state.customers;
    },
    get orders() {
      return state.orders;
    },
    get processedWebhooks() {
      return state.processedWebhooks;
    },
    async transaction(work) {
      const run = queue.then(async () => {
        const draft = cloneState(state);
        const result = await work(draft);
        state.products = draft.products;
        state.customers = draft.customers;
        state.orders = draft.orders;
        state.processedWebhooks = draft.processedWebhooks;
        return result;
      });
      queue = run.catch(() => {});
      return run;
    },
  };
}
