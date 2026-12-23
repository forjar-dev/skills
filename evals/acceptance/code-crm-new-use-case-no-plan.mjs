// The prompt does not name the new operation, so it is found by what it does: some operation the
// composition root exposes, and the fixture did not have, must return the contact of a given id,
// and, like the company one, raise a named error for an id nobody has.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { CRM_OPERATIONS, newOperations } from "./lib/operations.mjs";
import { verdict } from "./lib/verdict.mjs";

const BUILT_IN = new Set(["Error", "TypeError", "ReferenceError", "RangeError", "SyntaxError"]);

await verdict(async ({ load }) => {
  const container = (await load("src/apps/api/container.js")).buildContainer();
  const companyId = randomUUID();
  await container.companyCreator.create(companyId, "Initech");
  const [other, wanted] = [randomUUID(), randomUUID()];
  await container.contactCreator.create(other, companyId, "Ada", "ada@initech.example");
  await container.contactCreator.create(wanted, companyId, "Grace", "grace@initech.example");

  const finders = [];
  for (const operation of newOperations(container, CRM_OPERATIONS)) {
    try {
      const contact = await operation(wanted);
      if (contact?.id === wanted && contact?.email === "grace@initech.example") finders.push(operation);
    } catch {
      // an operation that needs something else
    }
  }
  assert.ok(finders.length > 0, "nothing the composition root exposes returns the contact of an id");

  const namesTheAbsence = async (find) => {
    try {
      await find(randomUUID());
      return false;
    } catch (error) {
      return !BUILT_IN.has(error.name);
    }
  };
  const outcomes = await Promise.all(finders.map(namesTheAbsence));
  assert.ok(outcomes.includes(true), "an unknown contact does not raise a named error, unlike an unknown company");
});
