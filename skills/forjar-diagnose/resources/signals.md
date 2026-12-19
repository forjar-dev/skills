# Signals for a diagnosis

A signal is anything that can go red on this bug and green when it is fixed. Take the cheapest rung that is real; climb only when it cannot answer.

## The ladder

| Rung | Signal | Use when |
|---|---|---|
| 1 | Recorded data: logs, metrics, traces, error reports | The failure already happened and left a trail. Cheapest: nothing to reproduce. |
| 2 | A failing test or script | You can trigger it on demand. This becomes the reproducing test for `forjar-testing`. |
| 3 | Replay of captured input | It depends on a real request, payload or file you can save and feed again. |
| 4 | The same input on two versions | It worked before. The difference is in the change set. |
| 5 | Bisect | It worked once and you can run a check at any commit or config step. |

If no rung is available, the first fix is the signal: add the smallest read-only instrumentation, or ask the owner for access. Instrumentation in production is a gate.

## Split the symptom before theorizing

Count by one dimension at a time and look for the one where the failures cluster:

- **Route or entry point**: does it fail everywhere or on one path?
- **Version or deploy**: does it start at a change?
- **Input**: size, encoding, tenant, date, empty or missing field.
- **Error class**: one message or several mixed together.
- **Time and load**: hour, day, concurrency, after a restart.

A cluster is a lead, not a cause. A symptom that spreads evenly across every dimension points at a shared dependency or at chance.

## Short recipes

**Flaky test.** Run it alone, many times, then in its suite order, then in random order. Fails only in suite: shared state or order. Fails alone at random: time, randomness, concurrency or an unawaited task. Make the failure frequent (loop, stress, fixed seed) before reading code. Never fix it with a retry or a longer sleep; a bounded wait for an asynchronous result in the test (`forjar-testing`) is not a retry.

**Slowness.** Measure where the time goes (profile, trace, query plan) before changing anything. Compare a slow and a fast request of the same route. Check what grew: data, calls per request, payload. Confirm with the same measurement after the change.

**Production incident.** Mitigate first if people are hurt and a reversible step exists, as an owner or the harness authorizes. Then read logs and metrics read-only, group by route, version and error class, and line the first failure up with deploys, configs and traffic. Redact secrets and personal data before quoting. Leave an always-on alert as the first-look signal.

## Not required

No specific vendor tool is needed. Use what the project already runs (`Observe` in the Project profile); a shell and the logs are enough to start.
