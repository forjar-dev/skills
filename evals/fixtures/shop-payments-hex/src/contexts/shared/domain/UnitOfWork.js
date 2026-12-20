export class UnitOfWork {
  async run(_work) {
    throw new Error("UnitOfWork.run not implemented");
  }
}
