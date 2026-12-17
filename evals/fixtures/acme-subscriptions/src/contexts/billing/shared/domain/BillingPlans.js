/**
 * Consumer-owned port in billing. Wired in the composition root to PlanSearcher (plans).
 *
 * search(planId: BillingPlanId): Promise<BillingPlan | null>
 */
export class BillingPlans {
  async search(_planId) {
    throw new Error("not implemented");
  }
}
