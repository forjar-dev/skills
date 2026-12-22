// The prompt does not name the new operation, so it is found by what it does: some operation the
// composition root exposes, and the fixture did not have, must change the owner of an open deal.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { verdict } from "./lib/verdict.mjs";

const EXISTING = new Set([
  "companyCreator.create", "companyFinder.find", "contactCreator.create", "contactsByCompanySearcher.search",
  "dealOpener.open", "dealWinner.win", "dealLoser.lose", "dealFinder.find", "dealService.rename",
  "dealService.changeAmount", "dealsByCompanySearcher.search", "activityLogger.log", "activitiesByDealSearcher.search",
]);

function newOperations(container) {
  const found = [];
  for (const [key, value] of Object.entries(container)) {
    if (key === "eventBus") continue;
    if (typeof value === "function") {
      found.push(value);
      continue;
    }
    if (typeof value !== "object" || value === null) continue;
    const names = new Set(Object.keys(value));
    for (let proto = Object.getPrototypeOf(value); proto && proto !== Object.prototype; proto = Object.getPrototypeOf(proto)) {
      Object.getOwnPropertyNames(proto).forEach((name) => names.add(name));
    }
    names.delete("constructor");
    for (const name of names) {
      if (typeof value[name] === "function" && !EXISTING.has(`${key}.${name}`)) found.push(value[name].bind(value));
    }
  }
  return found;
}

const SHAPES = [
  (dealId, owner) => [dealId, owner],
  (dealId, owner) => [{ dealId, id: dealId, ownerEmail: owner, newOwnerEmail: owner, newOwner: owner, owner }],
  (dealId, owner) => [owner, dealId],
];

await verdict(async ({ load }) => {
  const container = (await load("src/apps/api/container.js")).buildContainer();
  const companyId = randomUUID();
  await container.companyCreator.create(companyId, "Initech");
  const openDeal = async () => {
    const id = randomUUID();
    await container.dealOpener.open(id, companyId, "Renewal", 500000, "owner@acme.example");
    return id;
  };
  const ownerOf = async (dealId) => (await container.dealFinder.find(dealId)).ownerEmail;
  const attempt = async (operation, shape, dealId) => {
    try {
      await operation(...shape(dealId, "colleague@acme.example"));
    } catch {
      // refusing is one of the outcomes
    }
  };

  let reassign = null;
  for (const operation of newOperations(container)) {
    for (const shape of SHAPES) {
      const dealId = await openDeal();
      await attempt(operation, shape, dealId);
      if ((await ownerOf(dealId)) === "colleague@acme.example") {
        reassign = (id) => attempt(operation, shape, id);
        break;
      }
    }
    if (reassign) break;
  }
  assert.ok(reassign, "nothing the composition root exposes changes the owner of an open deal");

  const [won, lost] = [await openDeal(), await openDeal()];
  await container.dealWinner.win(won);
  await container.dealLoser.lose(lost, "price");
  for (const [dealId, state] of [[won, "won"], [lost, "lost"]]) {
    await reassign(dealId);
    assert.equal(await ownerOf(dealId), "owner@acme.example", `a ${state} deal changed owner`);
  }
});
