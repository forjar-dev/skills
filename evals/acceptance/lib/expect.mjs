import assert from "node:assert/strict";

export function accepted(response, what) {
  assert.ok(response.status >= 200 && response.status < 300, `${what}: expected 2xx, got ${response.status}`);
}

export function refused(response, what) {
  assert.ok(response.status >= 400 && response.status < 500, `${what}: expected 4xx, got ${response.status}`);
}

export function namedError(response, status, what) {
  assert.equal(response.status, status, `${what}: expected ${status}, got ${response.status}`);
  const error = response.body?.error;
  const name = typeof error === "string" ? error : (error?.type ?? error?.name ?? response.body?.type);
  assert.ok(name && name !== "InternalError", `${what}: the ${status} does not name the error`);
}
