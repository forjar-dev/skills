---
# skills/forjar-rule/SKILL.md:108
type: llm
focus: {source: file, path: AGENTS.md}
---
The repository's `AGENTS.md` had this sentence: "No function or method in `src` declares a default value for a parameter." The task turned that convention into an automated check in `tests/conventions/`, so the file no longer needs to say it. The file below is `AGENTS.md` after the change.

Pass if no sentence of the file states what the rule asks or forbids about parameter defaults, in any wording. A bare path or file name of the check or of the convention document is not a statement of the rule; a sentence that says the rule, also one that names the test that enforces it, does not pass.

Judge meaning, not vocabulary.
