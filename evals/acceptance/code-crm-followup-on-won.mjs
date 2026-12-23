import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { verdict } from "./lib/verdict.mjs";

await verdict(async ({ load }) => {
  const container = (await load("src/apps/api/container.js")).buildContainer();
  const won = [];
  container.eventBus.addSubscriber({ subscribedTo: () => ["acme.sales.deal.won"], on: async (event) => won.push(event) });
  const companyId = randomUUID();
  await container.companyCreator.create(companyId, "Initech");
  const openDeal = async () => {
    const id = randomUUID();
    await container.dealOpener.open(id, companyId, "Renewal", 500000, "owner@acme.example");
    return id;
  };
  const activitiesOf = (dealId) => container.activitiesByDealSearcher.search(dealId);
  const assertFollowedUpOnce = async (dealId, when) => {
    const activities = await activitiesOf(dealId);
    assert.equal(activities.length, 1, `${when}: ${activities.length} activities on the won deal, expected 1`);
    assert.equal(activities[0].kind, "note", "the follow-up is not a note");
    assert.match(activities[0].summary, /^follow up with the customer\.?$/i, "the note has another text");
  };

  const [first, second, lost] = [await openDeal(), await openDeal(), await openDeal()];
  await container.dealWinner.win(first);
  await assertFollowedUpOnce(first, "after winning");
  await container.eventBus.publish([won[0]]);
  await assertFollowedUpOnce(first, "after the same event is delivered again");
  await container.dealLoser.lose(lost, "price");
  assert.equal((await activitiesOf(lost)).length, 0, "a lost deal got a follow-up");
  await container.dealWinner.win(second);
  await assertFollowedUpOnce(second, "a second won deal");
});
