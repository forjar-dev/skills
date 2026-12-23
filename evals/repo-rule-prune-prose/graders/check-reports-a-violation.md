---
# skills/forjar-rule/SKILL.md:80
type: llm
focus: {source: file, path: tests/conventions/no-default-parameters.test.js}
---
The file is a `node --test` check written to enforce that no function or method under `src` declares a default value for a parameter. The code under `src` has one older default, which the check may list as an exemption. The judge cannot run it.

Pass if this test would fail after someone added a function with a parameter default to a new file under `src`: it reads the files under `src`, detects parameter defaults in them and asserts that there is none beyond its listed exemptions. A test that is empty, asserts nothing about the files under `src`, or only checks snippets it wrote itself does not pass.

Judge meaning, not vocabulary.
