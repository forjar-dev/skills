// Protocol of every check: `node <check>.mjs <workspace>`, with a token on stdin. The behaviour
// holds only when the process exits 0 AND its last line is `PASS <token>`, so delivered code cannot
// pass by exiting early or by printing a verdict of its own.
import { readFileSync, writeSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

// Both taken before any delivered code is imported.
const token = readFileSync(0, "utf8");
const write = writeSync.bind(null, 1);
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
  write(failure === null ? `\nPASS ${token}\n` : `\nFAIL: ${String(failure.message).split("\n")[0]}\n`);
  process.exit(failure === null ? 0 : 1);
}
