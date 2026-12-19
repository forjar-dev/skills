# PR body and PR Artifacts

Two surfaces, two jobs. The **PR body** is read in under 60 seconds and decides whether to open the rest. The **Artifacts tab** (`gh pr-artifact`) holds the evidence, research and review a reviewer opens only if needed. Never paste logs into the body.

## PR body

```markdown
## Problem
<2-3 sentences: who was affected and what changes. Link the plan or issue>

## Summary
<the smallest visual that makes the change obvious: Mermaid, a file tree or a diff sketch,
 plus the decisions a reviewer should know>

## Merge Danger
- **Door:** two-way (reversible) | one-way (irreversible, and why)
- **Blast radius:** <real reach of the impact>
- **Manual steps:** <only if any, with unticked boxes>
- **Undo:** <one line, or the exact steps in order; say what cannot be reversed>
- **Did not check:** <always explicit; "Nothing" only if everything was checked>

## Artifacts & Verification
- **Artifacts:** `evidence` · `research` · `review` (Artifacts tab, commit `<short-sha>`)
- **Ran:** `<command>` → `<real result>`
```

A repository template wins: put these four blocks in its shape. If the change moves state the code does not own (schema, stored data, flags, queues, jobs, emitted events), Door is one-way unless every step to reverse it is written under Undo.

## Artifact catalog

Publish only what helps the reviewer; never fill gaps.

1. **`research`** (`generic`): sources, discarded alternatives with trade-offs, data or the probe that grounds the design.
2. **`evidence`** (`generic` by default): before/after on the same input and state.
3. **`review`** (`generic`, for risky or multi-module changes): the three axes apart (Contracts/Spec, Architecture/Standards, Adversarial proven), each with its result, and the count `confirmed N, dropped M`.

## Type: `generic` by default, `embedded_html` only if static

- **`generic` (Markdown)** renders in the tab with no click: Mermaid (zoom and copy), tables, and images or videos attached with `--attach` (images up to 10 MiB, videos up to 100 MiB). Put the alt text in Markdown syntax, `![alt](file.png)`: the `#text` of `--attach` is not applied as `alt`.
- **`embedded_html`** only for a complex visual (SVG, styled tables, dependency maps), and **strictly static**: HTML, a `<style>` block and `<svg>`, fully self-contained, no CDN, **no `<script>` and no JS**. Inline JS does not run in the sandboxed viewer, so never rely on interaction or dynamic filters: render every state statically or attach screenshots in a `generic` artifact. GitHub does not render it by default (it shows the code and an external-content warning), so tell the reviewer in the PR body to press **Preview**.

## Versions and types

- Publish with `--commit <FULL 40-char OID>` of the verified `HEAD` (`git rev-parse HEAD`), never a short SHA.
- **Republish only if the content changed.** Each `publish` under the same `--name` adds a version and re-uploads attachments, even if identical. After a new commit with changed content, reuse the same `--name` with the new `--commit`.
- **A type is immutable per `--name`.** Publishing `embedded_html` over an existing `generic` (or the reverse) fails with `artifact type cannot change`; use a different name.
- `gh pr-artifact list <pr>` shows only artifacts of the current `HEAD`; use `list <pr> --commit all` to see earlier ones. In `view`, `--version` and `--json` are incompatible: pick one.

```
gh pr-artifact publish <pr> evidence.md#evidence --commit "$(git rev-parse HEAD)" --attach before.png --attach after.png
gh pr-artifact list <pr> --commit all
```

A `.md` file publishes as `generic` and a `.html` file as `embedded_html`; `--type` overrides it. The feature is in preview and may change without notice: check `gh pr-artifact publish --help` for the installed version.

## Fallback outside GitHub

If `gh pr-artifact` is not installed or enabled, the repository is not on GitHub, or the profile says `PR Artifacts: inline`: paste the compact evidence block into the PR body or a comment, collapsed if the host allows it, and record it under `Did not check`. Never block the PR on the extension.

## Publishing

A PR and its artifacts are public to everyone who can read the repository. Check each attachment for secrets, personal data and internal paths; publishing follows `forjar-workflow/resources/decisions.md`.
