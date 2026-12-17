/**
 * Port (sibling-module boundary inside plans). Wired in the composition root to PlanSearcher (plans).
 *
 * search(planId: PlanId): Promise<BundlePlan | null>
 */
export class BundlePlans {
  async search(_planId) {
    throw new Error("not implemented");
  }
}
