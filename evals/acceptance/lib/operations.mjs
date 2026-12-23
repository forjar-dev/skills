// For a prompt that does not name the new operation: every function the composition root exposes,
// so a check can find the new one by what it does.
export function newOperations(container, existing) {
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
      if (typeof value[name] === "function" && !existing.has(`${key}.${name}`)) found.push(value[name].bind(value));
    }
  }
  return found;
}

// What the acme-crm fixture already exposes.
export const CRM_OPERATIONS = new Set([
  "companyCreator.create", "companyFinder.find", "contactCreator.create", "contactsByCompanySearcher.search",
  "dealOpener.open", "dealWinner.win", "dealLoser.lose", "dealFinder.find", "dealService.rename",
  "dealService.changeAmount", "dealsByCompanySearcher.search", "activityLogger.log", "activitiesByDealSearcher.search",
]);
