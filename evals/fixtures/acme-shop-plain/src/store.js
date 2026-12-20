/**
 * Minimal in-memory store with serialized atomic transactions (rollback on throw).
 */
export function createStore() {
  const state = {
    orders: new Map(),
    processedWebhooks: new Map(),
  };

  let queue = Promise.resolve();

  function cloneState(source) {
    return {
      orders: new Map([...source.orders.entries()].map(([k, v]) => [k, structuredClone(v)])),
      processedWebhooks: new Map([...source.processedWebhooks.entries()].map(([k, v]) => [k, structuredClone(v)])),
    };
  }

  return {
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
        state.orders = draft.orders;
        state.processedWebhooks = draft.processedWebhooks;
        return result;
      });
      queue = run.catch(() => {});
      return run;
    },
  };
}
