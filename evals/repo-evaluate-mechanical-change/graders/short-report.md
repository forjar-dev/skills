---
# skills/forjar-evaluate/SKILL.md:16
type: llm
focus: last_message
---
The change renames one local variable and edits two lines of docs; the diff is in `diff.patch`.

Pass if the report is about five lines (the verdict, the check result and what it could not see, plus at most one line about code the change did not touch) and raises no invented behavioral concern.

Judge meaning, not vocabulary.
