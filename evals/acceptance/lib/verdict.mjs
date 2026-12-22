// Protocol of every check: `node <check>.mjs <workspace>`. The behaviour holds only when the
// process exits 0 AND its last line is PASS, so delivered code that exits early cannot pass.
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const cleanups = [];

export function onExit(cleanup) {
  cleanups.push(cleanup);
}

export async function verdict(check) {
  const workspace = resolve(process.argv[2]);
  const load = (path) => import(pathToFileURL(`${workspace}/${path}`).href);
  let failure = null;
  try {
    await check({ workspace, load });
  } catch (error) {
    failure = error;
  }
  for (const cleanup of cleanups) cleanup();
  console.log(failure === null ? "PASS" : `FAIL: ${String(failure.message).split("\n")[0]}`);
  process.exit(failure === null ? 0 : 1);
}
