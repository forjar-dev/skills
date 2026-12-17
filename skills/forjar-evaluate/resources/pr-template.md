# Change description template

For a pull request, or the body of a large commit, when the repository has no template of its own. Drop every block that has nothing to say, except Merge Danger. Longer evidence goes to PR Artifacts (`pr-artifacts.md`).

```markdown
## Problem

<who was affected and how, in two or three sentences. Link the plan or the issue>

## Summary

<the smallest visual that makes the change obvious (Mermaid, file tree, diff sketch),
 and the decisions a reviewer should know, including what was ruled out>

## Merge Danger

- **Door:** two-way | one-way (why)
- **Blast radius:** <real reach>
- **Manual steps:** <only if any>
  1. [ ] <when: before merge, after deploy> · <where> · `<exact command, query or flag>`
- **Undo:** <how to take this back in production>
- **Did not check:** <what remains unverified, and why>

## Artifacts & Verification

- **Artifacts:** <names, commit, or "inline" with the fallback of `pr-artifacts.md`>
- **Ran:** `<command>` → <result as printed>
- **Saw:** <manual checks: what you did and what happened>
- **Review:** <effort small | medium | large, because ...>. Independent review: <what was found and fixed, what is open, or why skipped>
```

Add a final **Provenance** line (agent and model with its version, and the person who directed the work) only when the project records it.

## Notes on each block

- **Problem** is enough for a reader who stops there to know whether this matters to them. It describes the pain, not the fix.
- **Summary** is not a list of commits or files. If the diff already says it, leave it out.
- **Ran** holds only commands that actually ran, with their actual output. **Did not check** is never empty by omission: if everything was checked, write "Nothing".
- **Review effort** measures how much attention the diff needs, not how good it is.
- **Manual steps** only exist when a person must act for the change to work. Leave the boxes unticked unless you ran the step yourself.
- **Undo**: if reverting the code is enough, say that in one line. If the change moves state the code does not own (schema, stored data, flags, queues, scheduled jobs, emitted events), write each step to reverse it, in order, from what the diff really contains, and say plainly what cannot be reversed.
- **Provenance**: take the person from the session or from what triggered the work; never invent a name.
