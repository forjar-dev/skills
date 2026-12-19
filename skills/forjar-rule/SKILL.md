---
name: forjar-rule
description: "Load when the user points out a broken convention or asks to enforce one or the repository's own, when the same mistake repeats, or after a diagnosed incident. Turns it into a fast check (type, lint rule, architecture test) and prunes the prose it replaces."
---

# Rule

Every correction a human has to repeat is a check nobody wrote. Documents get skipped, misread or never loaded. A red build does not. This skill writes the check, and keeps prose for the reason behind it and for what no machine can decide.

## Rule zero

Work with what the project already runs: its type checker, linters, test runner, hooks, CI and commit convention. A new tool or dependency needs the user's yes. `Stage` in the `# Project profile` of `AGENTS.md` decides how old violations are treated (step 4).

## Modes

- **From a correction** (default). The convention is the gap between what you wrote and what the user wanted, or what the user describes. One convention per run.
- **Harvest**. The project already has conventions, written down or only visible in the code, and wants them enforced. Read `resources/harvest.md`: it says how to collect them and how it changes the steps below.
- **Recurrence**. The same mistake happened a second time, or an incident was diagnosed. Read `resources/recurrence.md`: it says what counts as a class and which layer takes it.

## What makes a good check

| Property | Meaning |
|---|---|
| Complete | It covers the whole convention, not a convenient part of it. |
| Precise | It never fires on correct code. If a check has to judge whether a comment explains the intent well, the convention stays as prose: the tool cannot decide that reliably. How hard the check is to write does not matter. |
| Loud | It is an error. Agents treat warnings as noise. |
| Helpful | Its message tells the reader what to write instead and where the convention is explained. |
| Fair to old code | Under `live`, code that broke the convention before today is listed as exempt; the list can lose entries, never gain them without the user's yes. Under `pre-users`, old violations are fixed, not listed. |
| Proven | It was seen failing on a violation and passing on the project. |
| Independent | One convention, one check, one message, one exemption list. Each can be removed alone. |

## Steps

### 1. Write the convention card

Before touching any configuration, capture the convention, its scope, any allowed exceptions, its reason if known, and real code that follows and breaks it. For example:

```
Convention  Set an explicit expiry on every cache write.
Applies to  Calls to cache.set in src/catalog/.
Allowed     None, according to the team's cache guide.
Why         Catalog entries must not remain stale indefinitely.
Follows     cache.set(key, product, { ttlSeconds: 300 })
Breaks      cache.set(key, product)
```

If the convention has two readings or the scope is fuzzy, ask, in one message, with your recommended reading.

### 2. Map the toolchain

Find out, from the configuration and not from memory: the single command a contributor runs to verify a change and the CI job that runs it; every checker behind it and where new rules are declared; whether two sections that match the same file combine options or the later wins; how legacy code is already exempted; where checks have tests of their own; whether a hook checks files before a commit; whether something already enforces this convention, fully, partly or broken.

### 3. Choose the mechanism

Go up this ladder and stop at the first rung that is complete and precise for this convention, after confirming the installed version supports it:

1. **Types, compiler, formatter.** Best of all: the wrong code cannot be written.
2. **A rule the installed linter ships with.**
3. **A configurable rule of the installed linter**: banned imports, banned syntax, naming patterns, module boundaries.
4. **A plugin for the installed linter**, maintained by its community. A dependency: ask.
5. **A rule of your own** in a local plugin of the installed linter.
6. **A test in the existing runner**: an architecture test over the import graph, or a test over file names and contents. It covers what crosses files, what is not code and languages without a capable linter. Shapes: `resources/beyond-the-linter.md`.
7. **A new tool.** Last resort, with the user's yes.

Adjustments: extend a check that covers part of it; repair one that passes on the breaking snippet; if a later config section would replace an earlier one for the same rule and files, adding options there silently switches off the other convention, so use the next rung; if the user declines a dependency, drop to a rung that needs nothing new or keep it as prose.

If no rung is both complete and precise, skip to step 6. Conventions of these skills and their usual rung: `resources/catalog.md`.

### 4. Build it

- Declare it as an error over the whole scope. Put the allowed exceptions inside the rule's options or its file scope, each with a comment linking the document that permits it.
- Write the message for an agent: what to do instead, then `Convention: <path to the doc or to a file that does it right>`. If the tool has no custom messages, leave that line as a comment beside the rule.
- Run it over the whole project and size the violations from the tool's own output: a text search misses some cases and invents others.
- **By `Stage`.** `prototype`: add the check only if it blocks the experiment. `pre-users`: fix the whole bounded set of violations in the same change, as a separate refactor commit, and avoid an exemption list. `live`, or a set too large to fix safely: exempt.
- Exemptions, when needed: as narrow as the tool allows (a file, or a symbol inside it), through its native mechanism, else a list in the rule's own configuration, inline markers only if nothing else exists. Something must fail when an exempt entry stops violating the rule, so entries leave as code gets fixed; write next to the list that it only shrinks.
- If fixing an old violation means deciding something (which module owns a type), exempt it and say so.

### 5. Prove it

- **Fails**: show the check reports a violation with your message, with the check's own tests on synthetic snippets or by temporarily removing one entry from the exemption list. Never with a throwaway file the real lint would scan.
- **Passes**: the verification command is green on the project as it is.

Keep the failing and passing snippets as tests of the check when the project has a fast place for them. Otherwise create that place with the existing runner. A check that broke silently and a convention everyone follows both show zero errors: only a test tells them apart. The failing snippet must never be picked up by the real lint run.

Confirm the verification command, CI and the pre-commit hook (if any) all run the new check.

### 6. Record the convention

Every convention ends as one short file where the project keeps its conventions, usually `docs/<area>/`:

```
# <Convention>

<the rule, one imperative sentence>

Why: <the reason>

Checked by: <tool> → <rule or test name>
```

When no check could be complete and precise, replace the last line with:

```
Not checked: <why no exact check exists, one sentence>

Respects: <shortest real snippet>
Violates: <shortest realistic snippet from the same domain>
```

Leave `Why:` out rather than inventing it: show the draft and ask the user for the reason in one line. List the file in the documentation map of `AGENTS.md`.

### 7. Prune the prose

The check now says what the prose said. Search `AGENTS.md`, `docs/` and the skills the project keeps for sentences that state this convention and delete them, or reduce them to the one-line doc of step 6. Prose that duplicates a check drifts and costs context. Keep what no check can decide: the reason, the exceptions, the judgment.

### 8. Hand over

Keep each convention's check, tests, exemption list and documentation together. Report the convention, the rung used, how many entries the exemption list holds and how to retire one, what prose was pruned, or why it stayed as prose. The project or harness decides delivery. If publication permissions are unspecified, ask before publishing.

## Guarding the guards

- Your change failing a check is a reason to change your code, never the check, its configuration or its exemption list. If you believe the check is wrong, stop and say why.
- Adding an entry to an exemption list always needs the user's yes.
- If the agent supports hooks or permissions, deny it writes to check and exemption files. A prompt sentence is not a guardrail.

## What is not done

- A check that needs judgment, or one that silently covers half the convention.
- Warnings, rules disabled "for now", or (under `live`) migrating every old violation in the change that adds the check.
- A doc that repeats the check's message, or prose left beside the check that replaces it.
- A whole new linter for one rule a test in the existing runner could express.

## Checklist

- [ ] Is the convention card complete, with a real snippet on each side?
- [ ] Is the chosen rung the lowest one that is complete and precise?
- [ ] Does the message say what to do instead and where to read more?
- [ ] Did I fix or exempt by `Stage`, with a list that fails when an entry should leave?
- [ ] Did I see the check fail, then the project pass, and do the verification command, CI and the pre-commit hook run it?
- [ ] Is there one short doc, listed in `AGENTS.md`, and was the duplicated prose pruned?
