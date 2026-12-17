/**
 * Port owned by the activities context. Wired in the composition root to DealSearcher (sales).
 *
 * exists(dealId: ActivityDealId): Promise<boolean>
 */
export class ActivityDeals {
  async exists(_dealId) { throw new Error("not implemented"); }
}
