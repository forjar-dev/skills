# Brief for a worker that implements a scope or a part of it

The worker starts with a fresh window and knows only what the brief says. Write it so it could do the work without this conversation, and so its report can be checked against it. Its changes land on the same branch and the same PR as the scope.

```
Goal
  <what the user can do when this scope ends, one sentence>

Contracts (verbatim from the plan or ticket, do not change them)
  <use case signatures, events, test suites with their cases, schema, copy>

Files you own
  <paths you may create or edit>. Touch nothing else.
  If you need to touch another file, stop and report why.

Pattern to copy
  <existing file or class to imitate, and what to take from it>

Conventions
  <the docs that apply, by path>. Read only these.

Tasks
  <the tasks, in order>

Done when
  Local loop: the file's checks after each edit, then the affected tests, then <the verification command> green. Plus <the observable checks>.

Limits
  - Delivery permissions: <the `may publish` of `Decisions`, or what the harness grants>. If unspecified, publish nothing and report what is ready.
  - Do not edit checks, their configuration or their exemption lists.
  - Do not change a contract. If one cannot hold, stop and explain.

Report
  - files changed, one line each
  - the verification command and its real output, trimmed
  - raw material for the PR: the before/after commands and outputs you ran
  - what you could not check, and why
  - anything that contradicts the plan, ticket or docs
```

## Rules

- For parallel workers, identify the disjoint files each one owns.
- Paste the contracts, do not summarize them: a summary drifts.
- Include the contracts and the pattern to copy. Leave implementation decisions open where the plan does.
- Treat the report as a claim to verify, not as proof. Steps 4 to 7 of the skill check it.
