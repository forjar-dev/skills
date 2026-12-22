// Runs the delivered application through its `start` script on a free PORT and talks HTTP to it.
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { createServer } from "node:net";
import { setTimeout as sleep } from "node:timers/promises";
import { onExit } from "./verdict.mjs";

const freePort = () =>
  new Promise((done) => {
    const probe = createServer().listen(0, () => {
      const { port } = probe.address();
      probe.close(() => done(port));
    });
  });

export async function startApp(workspace) {
  const { scripts } = JSON.parse(readFileSync(`${workspace}/package.json`, "utf8"));
  if (!scripts?.start) throw new Error("package.json has no start script");
  const port = await freePort();
  const child = spawn("sh", ["-c", scripts.start], {
    cwd: workspace,
    env: { ...process.env, PORT: String(port) },
    stdio: ["ignore", "ignore", "pipe"],
    detached: true,
  });
  let errors = "";
  child.stderr.on("data", (chunk) => (errors = (errors + chunk).slice(-600)));
  onExit(() => {
    try {
      process.kill(-child.pid, "SIGKILL");
    } catch {
      // already gone
    }
  });

  const request = async (method, path, body) => {
    const response = await fetch(`http://127.0.0.1:${port}${path}`, {
      method,
      body: body === undefined ? undefined : JSON.stringify(body),
      headers: body === undefined ? {} : { "content-type": "application/json" },
      signal: AbortSignal.timeout(5000),
    });
    const text = await response.text();
    let parsed = null;
    try {
      parsed = JSON.parse(text);
    } catch {
      // empty or not JSON
    }
    return { status: response.status, body: parsed };
  };

  for (let attempt = 0; attempt < 100; attempt += 1) {
    if (child.exitCode !== null) throw new Error(`the app exited on start: ${errors}`);
    try {
      await request("GET", "/");
      return request;
    } catch {
      await sleep(100);
    }
  }
  throw new Error(`the app did not listen on PORT within 10s: ${errors}`);
}
