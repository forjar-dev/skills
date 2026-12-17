# Pattern: plain

A script, tool, spike or single-purpose service with no invariants worth protecting. The structure is the code itself.

## Shape

```
src/
  main.ts            # entry point: read input, call, write output
  <thing>.ts         # one file per cohesive piece of logic, named by what it does
tests/
  <thing>.test.ts
```

- Functions over classes. No layers, ports, containers or folders named after technical roles.
- Group by what the code does, not by kind. Split a file when it has two reasons to change, not when it is long.
- Input and output (files, network, clock, randomness) are plain arguments or small functions at the edge, so the logic in the middle stays callable from a test with no setup.
- Configuration comes from the environment, read once in `main`.

## Tests

- Test the behavior through the function or command a user would run: real inputs, real outputs.
- Replace only what is slow or non-deterministic (network, clock) with the simplest stand-in. No mothers, no port doubles.
- A bug starts with a test that reproduces it.

## Climb when

- A second flow shares data or rules with the first: group by feature (`feature-crud`).
- The first invariant appears (a rule beyond format validation that must hold everywhere): put it in one named place and consider `feature-crud` or `modular`.
- A second consumer or entry point needs the same logic: extract the logic behind one function with a plain-data signature.

## Do not

- Create `domain/`, `services/`, `utils/` or `interfaces/` folders "to be ready".
- Wrap a library in your own class with one caller (fails the deletion test).
- Keep code for a prior shape after restructuring: in `prototype` and `pre-users`, delete it in the same change.
