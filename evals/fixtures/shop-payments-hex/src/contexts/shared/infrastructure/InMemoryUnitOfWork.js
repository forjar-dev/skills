import { UnitOfWork } from "../domain/UnitOfWork.js";

/** Serialized in-memory UnitOfWork with snapshot/restore rollback across registered stores. */
export class InMemoryUnitOfWork extends UnitOfWork {
  constructor(stores) {
    super();
    this.stores = stores;
    this.queue = Promise.resolve();
  }

  async run(work) {
    const execution = this.queue.then(async () => {
      const snapshots = this.stores.map((store) => store.snapshot());
      try {
        return await work();
      } catch (error) {
        this.stores.forEach((store, index) => store.restore(snapshots[index]));
        throw error;
      }
    });
    this.queue = execution.catch(() => {});
    return execution;
  }
}
